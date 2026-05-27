# Polymarket API Integration — Edge Scoring + Trading Architecture

## Architecture (polymarket-auto)

```
src/lib/
  polymarket-api.ts    — Gamma API client with DNS hijack bypass (--resolve curl)
  trading-service.ts   — CLOB trading via viem on Polygon (buyYes, buyNo, USDC approval)
  edge-scorer.ts       — Multi-signal fusion: price momentum, volume surge, wallet conviction, liquidity depth + Grok analysis
  risk-guardian.ts     — Pre-trade risk checks: daily loss, drawdown, position size, category concentration, cooldown
  wagmi-config.ts      — RainbowKit getDefaultConfig with WalletConnect project ID
  db.ts                — Prisma client singleton
  store.ts             — Zustand store (wallet state, live trades, agent decisions, toasts)

src/app/api/
  agent-decide/route.ts  — Single-market Grok decision with Kelly sizing
  edge-score/route.ts    — Batch edge scoring with optional risk guardian checks
  kelly/route.ts         — Kelly criterion calculator (full/half/quarter)
  markets/route.ts       — Market data with mock fallback for ISP blocks
  trades/route.ts        — Trade history from Polymarket API
  wallets/route.ts       — DB wallet leaderboard
  wallet-connect/route.ts — CRUD for connected wallets in DB

src/hooks/
  usePolymarketTrading.ts — Client-side hook: USDC allowance check, buyYes/buyNo, toast notifications, live trade feed
  useLiveData.ts          — React Query polling hook replacing dead WebSocket/simulation
```

## Polymarket Contract Addresses (Polygon Mainnet)

| Contract | Address | Notes |
|----------|---------|-------|
| Conditional Tokens Framework (CTF) | `0x4D97DCd97eC945f40cF65F87097ACe5EA0476045` | Gnosis CTF, holds YES/NO positions |
| USDC (Polygon PoS Bridge) | `0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174` | 6 decimals |
| NEG_RISK Exchange | `0xC5d563A36AE78145C45a50134d48A1215220f80a` | Binary market adapter |

IMPORTANT: AI-generated addresses are frequently truncated. Always validate 42 chars (0x + 40 hex digits).

## Edge Score Signal Fusion

Four quantitative signals per market, each 0-1 normalized:
- **Price momentum** — distance of YES price from 0.5 (market conviction)
- **Volume surge** — sigmoid normalized against $50k midpoint
- **Wallet conviction** — edge trader activity on market from DB (fallback 0.3)
- **Liquidity depth** — sigmoid normalized against $25k midpoint

Signals fed to Grok-4.20 with structured prompt → TRUE_PROB + CONFIDENCE + REASONING.
Edge in basis points = (grokTrueProb - marketYesPrice) * 10000.
Quarter-Kelly for position sizing.

## Risk Guardian Checks (configurable)

| Check | Default |
|-------|---------|
| Max daily loss | 5% of capital |
| Max drawdown | 15% from peak |
| Max position size | 10% of capital |
| Max category concentration | 30% of capital |
| Min confidence | 60 |
| Min edge | 500bps (5%) |
| Cooldown per market | 30 minutes |

Returns: `{ allowed, reasons[], warnings[], adjustedSizeUSD }`

## ISP DNS Hijack Bypass (Australia/ACMA)

Polymarket API endpoints blocked at DNS level. Solution: curl with `--resolve` flag to Cloudflare IP.

```bash
curl --resolve 'gamma-api.polymarket.com:443:104.18.33.93' https://gamma-api.polymarket.com/markets
```

polymarket-api.ts implements this via `child_process.exec` with fallback chain across multiple endpoints.

## WalletConnect (Reown) Project ID

WalletConnect rebranded to Reown. Dashboard at https://dashboard.reown.com. Free project ID enables mobile wallet QR pairing. Without it, only injected wallets (MetaMask, Rainbow extension) work.

Config pattern (in `wagmi-config.ts`):
```typescript
import { getDefaultConfig } from '@rainbow-me/rainbowkit'
export const config = getDefaultConfig({
  appName: 'Polymarket Auto',
  projectId: process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID!,
  chains: [polygon],
  ssr: true,
})
```

Env var: `NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID`

## Simulation → Live Data Migration

Replaced `useSimulation.ts` (dead code generating fake trades/decisions) and `useWebSocket.ts` (socket.io never connected) with `useLiveData.ts` — React Query polling hook:

- Markets: `/api/markets` every 30s → `updateMarket()` in Zustand
- Edge scores: `/api/edge-score` every 90s → `addAgentDecision()` in Zustand
- Wallets: `/api/wallets` every 60s

The simulation files remain in repo as dead code until full Phase 3 verification completes.

## Duplicate Code Audit Pattern

When AI suggests adding new files to an existing project, ALWAYS:
1. List existing files in the target area (`find src/lib -type f`)
2. Read each existing file that could overlap
3. Identify what's genuinely new vs. duplication
4. Only add the delta — no rewrites of working code

In polymarket-auto, an AI suggested adding `client.ts`, `edge-scorer.ts`, `types.ts`, `utils.ts` — but `client.ts` would duplicate `polymarket-api.ts`, `types.ts` would duplicate existing Prisma/Zustand types. Only the multi-signal edge scorer and risk guardian were genuinely new.
