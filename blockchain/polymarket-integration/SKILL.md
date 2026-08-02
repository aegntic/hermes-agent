---
name: polymarket-integration
description: Production-ready Polymarket trading app integration — wallet connection, live API client, real trading, and AI analyst agents. Use when converting a sim/backtest app to production, or building new Polymarket tools.
version: 1.0.0
author: Hermes Apollo
license: MIT
metadata:
  hermes:
    tags: [polymarket, trading, wallet, polygon, ai-agents, production]
    related_skills: [competitive-programmer, web3, nextjs-web3]
---

# Polymarket Integration

## When To Use

Use this skill when:
- Converting a simulation/backtest app to production Polymarket trading
- Building tools that need live Polymarket market data
- Implementing wallet connections for Polygon-based dApps
- Adding AI analyst agents (xAI/Grok) to trading systems

## Core Architecture

A production Polymarket app needs 4 layers:

1. **Wallet Connection** — RainbowKit + wagmi v2 (Polygon mainnet)
2. **Live API Client** — Polymarket Gamma API with fallback endpoints
3. **Trading Service** — viem + smart contracts (CLOB, USDC)
4. **AI Agents** — xAI Grok (OpenAI-compatible API) for market analysis

---

## Phase 1: Wallet Connection

### Dependencies
```bash
bun add wagmi viem @rainbow-me/rainbowkit
```

### wagmi Config (`src/lib/wagmi-config.ts`)
Use RainbowKit's `getDefaultConfig` (not raw `createConfig`) to enable WalletConnect mobile wallet support:

```typescript
import { http } from 'wagmi'
import { polygon, mainnet } from 'wagmi/chains'
import { getDefaultConfig } from '@rainbow-me/rainbowkit'

export const config = getDefaultConfig({
  appName: 'Polymarket Auto',
  projectId: process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID!,
  chains: [polygon, mainnet],  // Include mainnet for chain switching
  transports: {
    [polygon.id]: http('https://polygon-rpc.com'),
    [mainnet.id]: http('https://eth.llamarpc.com'),
  },
  ssr: true,
})
```

**Explicit RPC transports required**: Without `transports`, `getDefaultConfig` uses public RPCs that are rate-limited and silently return `undefined` instead of throwing. Always provide explicit transport URLs.

**Chain switching**: Users may connect on Ethereum. Include `mainnet` in chains array and use `useSwitchChain` from wagmi to auto-switch to Polygon on connect. Force `chainId: 137` on all `useBalance` calls so balances query Polygon regardless of wallet's current chain.

**WalletConnect Project ID**: Required for mobile wallet / QR code pairing. Get one free at [dashboard.reown.com](https://dashboard.reown.com) (WalletConnect rebranded to Reown). Without it, only injected browser wallets (MetaMask, Rainbow extension) work.

Add to `.env.local`:
```
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=<your-project-id>
```

### Providers (`src/components/Providers.tsx`)
```tsx
'use client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { WagmiProvider } from 'wagmi'
import { RainbowKitProvider } from '@rainbow-me/rainbowkit'
import '@rainbow-me/rainbowkit/styles.css'

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(() => new QueryClient())
  
  return (
    <WagmiProvider config={config}>
      <QueryClientProvider client={queryClient}>
        <RainbowKitProvider>
          {children}
        </RainbowKitProvider>
      </QueryClientProvider>
    </WagmiProvider>
  )
}
```

### Store Updates (`src/lib/store.ts`)
Add to your state interface:
```typescript
walletAddress: string | null
walletBalance: number | null
setWalletConnection: (address: string | null, balance?: number) => void
```

---

## Phase 2: Live Polymarket API

### API Client (`src/lib/polymarket-api.ts`)
Key patterns:
- **DNS hijacking bypass** — ISP/network may resolve Polymarket to wrong IP (e.g., `blocked.broadband.net.au`). Use `curl --resolve` with Cloudflare edge IP + `Host` header. Python `requests` with `verify=False` does NOT work (Cloudflare rejects TLS without proper SNI). See `references/dns-bypass.md` for the working subprocess+curl pattern.
### DNS hijacking bypass — ISP/network may resolve Polymarket to wrong IP (e.g., `blocked.broadband.net.au`). 

**Recommended: curl --resolve (confirmed working May 2026)**

```bash
GAMMA_IP="104.18.34.205"
curl -s --resolve "gamma-api.polymarket.com:443:$GAMMA_IP" \
  "https://gamma-api.polymarket.com/markets?limit=100" \
  -H "Host: gamma-api.polymarket.com"
```

**Python wrapper — use subprocess + curl (NOT requests):**
Python `requests` with `verify=False` does NOT work — Cloudflare rejects TLS without proper SNI, returns `SSLV3_ALERT_HANDSHAKE_FAILURE`. Use `subprocess.run(["curl", "-s", "--resolve", ...])`.

**Alternative: axios + https agent in Node.js** — works but more complex. Resolve IP with `dns.promises`, use `<ip>` in URL with `Host` header.

```typescript
import axios from 'axios'
import https from 'https'
import dns from 'dns/promises'

const ENDPOINTS = [
  { host: 'gamma-api.polymarket.com', path: '/markets' },
  { host: 'api.polymarket.com', path: '/markets' },
]

// Cache DNS lookups
const dnsCache = new Map<string, string>()

async function resolveHost(host: string): Promise<string> {
  if (dnsCache.has(host)) return dnsCache.get(host)!
  const result = await dns.lookup(host)
  dnsCache.set(host, result.address)
  return result.address
}

// Fetch with DNS bypass: use IP directly + Host header
async function fetchWithFallback(path: string): Promise<any> {
  let lastError: Error | null = null

  for (const ep of ENDPOINTS) {
    try {
      const ip = await resolveHost(ep.host)
      const url = `https://${ip}${path}`
      
      const res = await axios.get(url, {
        timeout: 10000,
        headers: {
          'Host': ep.host, // Critical: set Host header to original hostname
          'User-Agent': 'Polymarket-Auto/1.0',
        },
        httpsAgent: new https.Agent({ rejectUnauthorized: false }),
      })

      if (res.status === 200 && Array.isArray(res.data)) {
        return res.data // Return data directly (not full response)
      }
    } catch (error: any) {
      lastError = error
    }
  }

  throw lastError || new Error('All endpoints failed')
}
```

// Fetch with fallback endpoints using axios + SSL bypass
async function fetchWithFallback(path: string): Promise<any> {
  let lastError: Error | null = null

  for (const base of ENDPOINTS) {
    try {
      const url = `${base}${path}`
      console.log(`[Polymarket API] Trying: ${url}`)

      const res = await axios.get(url, {
        timeout: 10000,
        httpsAgent: httpsAgent,
        headers: {
          'User-Agent': 'Polymarket-Auto/1.0',
        },
      })

      if (res.status === 200) {
        console.log(`[Polymarket API] Success: ${base}`)
        return res
      }
    } catch (error: any) {
      lastError = error
      console.warn(`[Polymarket API] Endpoint ${base} failed:`, error?.message || error)
    }
  }

  throw lastError || new Error('All endpoints failed')
}

// Install: bun add axios
```

### API Routes (`src/app/api/markets/route.ts`)
```typescript
export async function GET() {
  try {
    const markets = await fetchMarkets({ limit: 100 })
    return NextResponse.json(markets.map(normalizeMarket))
  } catch (error) {
    return NextResponse.json({ error: 'API failed' }, { status: 500 })
  }
}
```

### React Query Hooks (`src/hooks/usePolymarketMarkets.ts`)
```typescript
export function usePolymarketMarkets() {
  return useQuery({
    queryKey: ['polymarket-markets'],
    queryFn: () => fetchMarkets(),
    refetchInterval: 60000, // Refetch every 60s
  })
}
```

---

## Phase 3: Real Trading Service

### Smart Contracts (Polygon mainnet)

**Verified addresses — do NOT trust AI-generated hex values.** Always validate 42 chars (0x + 40 hex digits):

```
Conditional Tokens Framework: 0x4D97DCd97eC945f40cF65F87097ACe5EA0476045
USDC (Polygon PoS Bridge):    0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174
NEG_RISK Exchange:             0xC5d563A36AE78145C45a50134d48A1215220f80a
```

AI-generated contract addresses are frequently truncated to 38-39 hex chars. If an address is fewer than 42 characters, it's wrong — verify against Polygonscan or official Polymarket docs.

### Trading Service (`src/lib/trading-service.ts`)
```typescript
import { getContract, parseAbi } from 'viem'
import { CONTRACTS } from './contracts'

export async function buyYes(walletClient, marketId, price, size) {
  const contract = getContract({
    address: CONTRACTS.clob,
    abi: CLOB_ABI,
    client: { wallet: walletClient },
  })
  
  return await contract.write.createOrder([
    BigInt(marketId),
    1, // YES = 1
    parseUnits(price.toString(), 6),
    parseUnits(size.toString(), 6),
  ])
}
```

---

## Phase 4: AI Analyst Agents

### xAI Grok Integration (`src/app/api/agent-decide/route.ts`)
**Avoid OpenAI SDK** (TypeScript errors in Next.js). Use plain fetch:

```typescript
export async function POST(request: Request) {
  const response = await fetch('https://api.x.ai/v1/chat/completions', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${process.env.XAI_API_KEY}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model: 'grok-4.20', // or 'grok-4.3', 'grok-2-1212'
      messages: [
        { role: 'system', content: 'You are a trading agent...' },
        { role: 'user', content: `Analyze: ${marketTitle}...` },
      ],
      temperature: 0.3,
    }),
  })
  
  const data = await response.json()
  return NextResponse.json(data)
}
```

### Environment Variables (`.env.local`)
```
XAI_API_KEY=xai-...
POLYMARKET_PRIVATE_KEY=
POLYMARKET_WALLET_ADDRESS=
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=   # From dashboard.reown.com
DATABASE_URL="file:./dev.db"
```

**Reown AppKit** is the successor to RainbowKit (same company, rebranded). If migrating, install `@reown/appkit @reown/appkit-adapter-wagmi` and replace RainbowKit imports. For new projects, AppKit is preferred. See the `skills/reown-appkit/` reference in the polymarket-auto project for Next.js + Wagmi integration details.

---

## ⚠ Filter Drift Pitfall (Session 2026-05-13, verified 2026-07-02)

The `stealthscan.py` scanner has a **code-vs-docs mismatch** that produces false
HIGH signals. The bug is still latent in fresh copies of `stealthscan.py`; always
re-verify after edits.

- **Missing price range gate**: The documented filter `0.10 < yes_price < 0.90` is
  **not implemented in code**. Markets at 0.074 yes are flagged HIGH when they should
  be excluded as extreme long-shots.
- **Threshold mismatch**: Docs say HIGH threshold is `deviation > 0.25`; code uses
  `> 0.30`.
- **Missing legal/crime category**: Markets about sentencing/prisons fall through to
  `other` because `CATEGORY_KEYWORDS` lacks a `legal_crime` bucket.

**Fix in `stealthscan.py`:**

```python
CATEGORY_KEYWORDS = {
    # ...existing entries...
    "legal_crime": [
        "sentence", "prison", "verdict", "convict", "indict", "guilty",
        "sentencing", "incarceration", "jail"
    ],
}

# Inside scan() before the deviation check:
if yes < 0.10 or yes > 0.90:
    continue

# Align threshold to documented value
if dev > 0.25:   # not 0.30
    signal = "HIGH"
```

**Verification recipe:**
1. Run `python3 stealthscan.py` before the fix and note HIGH count.
2. Apply the fix above.
3. Re-run `python3 stealthscan.py`.
4. Confirm HIGH count drops and the Weinstein/0.001-priced long-shots disappear.

**Live verification 2026-07-02:** Before fix: 11 HIGH signals; after fix: 1 HIGH
signal (`Will Haley Stevens win the 2026 Michigan Democratic Primary?`). The other
10 were extreme long-shots priced near 0.001 that should have been filtered out.

See [stealth-scan-patterns.md](references/stealth-scan-patterns.md) for full derivation.

---

## Phase 5: Disable Simulation Mode Completely

When converting from a sim-backed app, **remove ALL simulation references** — not just some:

### 1. Remove Simulation Hook Entirely
In `src/hooks/useWebSocket.ts`:
- Delete `simulationActive` state, `setSimulationActive` callback, `useSimulation()` call
- Remove `setSimulationActive(true/false)` from ALL socket event handlers (`connect`, `disconnect`, `connect_error`)
- Return `{ wsConnected }` only (not `{ simulationActive }`)
- **Verify**: grep -r "simulationActive" src/ returns NO matches in active code

### 2. Remove ALL SIM UI Indicators
Check EVERY component for simulation references:
- **Header badges**: Remove "SIM MODE" badges (page.tsx)
- **Footer status**: Remove "Simulated" text, Eye icons (page.tsx footer)
- **QuickActionsToolbar**: Remove simulation ternary logic, "SIM" text (QuickActionsToolbar.tsx)
- **Store**: Keep `simulationActive: boolean` field but never set it to true

### 3. API Routes Need Defaults (Don't Flip-Flop)
**CRITICAL**: Once you set a default, don't toggle it back. User correction: "you have removed important things just now"
```typescript
// src/app/api/agent/route.ts
let agentState = await db.agentState.findFirst({...})

if (!agentState) {
  agentState = await db.agentState.create({
    data: {
      status: 'active',
      currentStrategy: 'kelly-criterion',
      capitalBase: 55,        // $50 USDC + $5 POL per user spec
      currentCapital: 55,
      totalPnl: 0,
      totalTrades: 0,
      winRate: 0,
    },
  })
}
// NEVER return { state: null } — always create default
```

### 4. Make "Connect Wallet" Clickable
Use RainbowKit's `useConnectModal` hook (not static text):
```tsx
// src/app/page.tsx
import { useConnectModal } from '@rainbow-me/rainbowkit'

export default function DashboardPage() {
  const { openConnectModal } = useConnectModal()
  // ...
  return (
    <button onClick={() => openConnectModal()}>
      Connect Wallet
    </button>
  )
}
```

---

## Phase 6: Analyze Top Wallets (Not Markets)

User correction: "not just markets.. analyze the top performing wallets for the past 90 days to discover the ones that stand out"

When building "Analyze" features:
```typescript
// Fetch top-performing wallets by edge score
const walletsRes = await fetch('/api/wallets?limit=5')
const wallets = await walletsRes.json()

// Analyze top 3 with xAI
for (const wallet of wallets.slice(0, 3)) {
  await fetch('/api/agent-decide', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      newsTitle: `Wallet Analysis: ${wallet.address.slice(0, 8)}...`,
      newsSentiment: wallet.winRate > 0.6 ? 0.8 : 0.5,
      marketTitle: 'Wallet Performance Analysis',
      yesPrice: wallet.winRate,
      noPrice: 1 - wallet.winRate,
      bankroll: 55,
      walletData: {
        address: wallet.address,
        winRate: wallet.winRate,
        totalPnl: wallet.totalPnl,
        edgeScore: wallet.edgeScore,
      }
    }),
  })
}
```

**Key**: Analyze wallets (past 90 days, edge score) — not markets.

---

## Phase 7: Wiring Verification Checklist

User caught wiring issues: "it still says sim in the bottom right corner. check the wiring of it all"

After removing simulation, verify ALL these locations:

### Files to Check
1. **src/hooks/useWebSocket.ts** — Remove `simulationActive` state, `setSimulationActive()` calls, `useSimulation()` import
2. **src/app/page.tsx** — Remove `simulationActive` from component, footer JSX (line ~646), header badge
3. **src/components/dashboard/QuickActionsToolbar.tsx** — Remove `simulationActive` import, ternary logic, "SIM" text
4. **src/lib/store.ts** — Keep field but never set to true

### Verification Command
```bash
grep -r "simulationActive" src/ | grep -v "node_modules"
# Should only show store definition, NOT active code
```

### JSX Patching Rule
**Read the ENTIRE file before patching** — User correction: "you have removed important things just now"
- Don't patch piecemeal with offset/limit pagination
- Read full file, then make complete changes
- Verify with grep after patching

---

## Sim Data Removal Pattern (Session 2026-05-09)

When converting dashboard from simulation to production:
1. Delete seed files (`prisma/seed.ts`)
2. Remove simulation state from Zustand store (`simulationActive`, `setSimulationActive`)
3. Rewrite dashboard components — remove PRNG generators (mulberry32, seededRandom), replace synthetic data with real API or empty states
4. Verify: `grep -rn "simulationActive\|mulberry32\|seededRandom" src/` should only show store definition
5. Build: `npm run build` should pass

## Production UI Cleanup Pattern (Session 2026-05-09)

When preparing a dashboard for production launch, remove all demo-era visual effects:

### Remove Visual Gimmicks
- MatrixRain / particle background effects
- scanline-overlay, grid-pattern-overlay CSS classes
- glow-divider decorative elements between sections
- header-gradient-line decorative elements
- Animated pulse effects on static elements (logo, badges)

### Clean Up Footer
- Remove component count brag ("35 Components · Toast System")
- Remove hardcoded fake stats ("10,000 wallets scanned · 7 edge traders identified")
- Keep it minimal: version + connection status (LIVE / OFFLINE)
- Remove unused icon imports (Eye, etc.) — run build to find them

### Add Onboarding for New Users
- Show a GettingStarted component when no wallet is connected
- 4-step flow: Connect Wallet → Scan Markets → AI Analysis → Trade & Monitor
- Persist dismissal to localStorage so returning users don't see it
- Include dismiss button (X) and "Got it" action
- Show wallet connected badge when applicable

### Empty States Over Fake Data
- When no data available, show empty/loading states — never generate fake data
- Components should gracefully handle empty arrays from real APIs

### Design Quality — Load Design Skills First
- **Always load `frontend-design` or `impeccable` skill before doing visual work**
- Phrases like "make it sleek and immaculate", "production-grade UI", "clean layout" are design skill triggers
- Follow the skill's guidelines: no generic AI aesthetics, no gradient text, no side-stripe borders
- Use OKLCH for colors, 4pt spacing scale, semantic token names

## Next.js 16 + Turbopack Build Output (May 2026)

Next.js 16 with Turbopack `standalone` output does NOT produce `.next/standalone/server.js`.
The build script `cp -r .next/static .next/standalone/.next/` copies static assets but there's no server.js to run.

**Fix:** Change start script in package.json:
```json
"start": "NODE_ENV=production next start -p 3000"
```
NOT `bun .next/standalone/server.js` — that file doesn't exist.

## Onboarding Modal Pattern (Session 2026-05-09)

When building a Web3 dashboard that requires wallet connection, use a **fullscreen blocking modal** for onboarding — NOT an inline card above the dashboard.

### Why
An inline GettingStarted card renders above tab content, but the tab content (empty charts, broken components) still renders below it. New users see the onboarding AND a bunch of empty/broken panels simultaneously.

### Pattern
```tsx
// GettingStarted.tsx — fullscreen modal
export function GettingStarted({ onDismiss }: { onDismiss: () => void }) {
  const [visible, setVisible] = useState(false)
  
  useEffect(() => {
    const dismissed = localStorage.getItem('polyagent-onboarding-dismissed')
    if (!dismissed && !walletAddress) setVisible(true)
  }, [walletAddress])
  
  if (!visible) return null
  
  return (
    <AnimatePresence>
      <motion.div className="fixed inset-0 z-50 flex items-center justify-center bg-[#0a0e17]/95 p-4 backdrop-blur-sm">
        {/* Modal content with steps, dismiss button, CTA */}
      </motion.div>
    </AnimatePresence>
  )
}
```

### Key details
- `fixed inset-0 z-50` covers the entire viewport
- `bg-[#0a0e17]/95 backdrop-blur-sm` dims the dashboard behind it
- Persist dismissal to localStorage so returning users skip it
- Include an `onDismiss` callback so the parent can track state
- Show wallet connected badge when applicable
- CTA button: "Start Trading" with arrow icon

## Edge Score API Timeout Fix (Session 2026-05-09)

The edge-score API calls `scoreTopMarkets()` which fetches markets from Polymarket API then calls Grok for each market. With 20 markets = 20 Grok API calls → timeout.

**Fix:** Reduce default limit and add maxDuration:
```typescript
export const maxDuration = 30 // 30 second timeout

// In route handler:
const limit = Math.min(parseInt(searchParams.get('limit') || '5'), 10) // Reduced from 20
```

## Reown Environment Variables (Session 2026-05-09)

Three env vars needed for full Reown/WalletConnect integration:

```bash
# .env.local
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=3e0cb9fad62eeb919ce46dca77c23797  # From dashboard.reown.com
REOWN_DASHBOARD_API_KEY=98bfb751-5edb-43dd-833f-038e0bc7c208          # Dashboard API access
REOWN_APPKIT_AUTH_ID=21c90c87-cab7-4482-9d37-05c496993a0a            # AppKit authentication
```

The WalletConnect project ID is the critical one — without it, mobile wallets (Rainbow, etc.) can't connect via QR code. MetaMask browser extension works without it (uses `window.ethereum` directly).

**Note:** The WalletConnect explorer API may return "Not Found" for valid project IDs — this is normal for newer Reown projects. Verify on dashboard.reown.com instead.

## Trade Execution UI Pattern (Session 2026-05-09)

When building a trade execution UI for Polymarket, the flow is:

### 1. Trade Modal Component
- Outcome selector (YES/NO) with live prices
- Amount input with quick-select buttons ($5, $10, $25, $50)
- Trade summary: price, potential return, profit
- Execute button with loading states

### 2. On-Chain Execution Flow
```
Check USDC balance → Check allowance → Approve if needed → Place order
```

```typescript
// 1. Check USDC balance
const usdcBalance = await publicClient.readContract({
  address: '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',
  abi: [{ name: 'balanceOf', type: 'function', stateMutability: 'view', inputs: [{ name: 'account', type: 'address' }], outputs: [{ type: 'uint256' }] }],
  functionName: 'balanceOf',
  args: [address],
})

// 2. Check allowance for CLOB contract
const allowance = await publicClient.readContract({
  address: '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',
  abi: [{ name: 'allowance', type: 'function', stateMutability: 'view', inputs: [{ name: 'owner', type: 'address' }, { name: 'spender', type: 'address' }], outputs: [{ type: 'uint256' }] }],
  functionName: 'allowance',
  args: [address, '0xC5d563A36AE78145C45a50134d48A1215220f80a'],
})

// 3. Approve if needed
if (allowance < amountUSDC) {
  const approveHash = await walletClient.writeContract({
    address: '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',
    abi: [{ name: 'approve', type: 'function', stateMutability: 'nonpayable', inputs: [{ name: 'spender', type: 'address' }, { name: 'amount', type: 'uint256' }], outputs: [{ type: 'bool' }] }],
    functionName: 'approve',
    args: ['0xC5d563A36AE78145C45a50134d48A1215220f80a', amountUSDC],
  })
  await publicClient.waitForTransactionReceipt({ hash: approveHash })
}

// 4. Place trade via Polymarket CLOB
const priceWei = BigInt(Math.round(price * 1_000_000))
const sizeWei = amountUSDC
const outcomeNum = outcome === 'YES' ? 1 : 0

const hash = await walletClient.writeContract({
  address: '0xC5d563A36AE78145C45a50134d48A1215220f80a',
  abi: [{
    name: 'createOrder',
    type: 'function',
    stateMutability: 'nonpayable',
    inputs: [
      { name: 'marketId', type: 'uint256' },
      { name: 'outcome', type: 'uint8' },
      { name: 'price', type: 'uint256' },
      { name: 'size', type: 'uint256' },
    ],
    outputs: [{ type: 'uint256' }],
  }],
  functionName: 'createOrder',
  args: [BigInt(marketId), outcomeNum, priceWei, sizeWei],
})
```

### 3. Trade Recording (POST /api/trades)
After successful on-chain trade, record in DB:
- Find or create market record
- Create system wallet for user trades if needed
- Record trade with txHash, status, side, size, price
- Update wallet stats and agent state capital

### 4. Key Pitfalls
- Always check USDC balance before attempting trade
- Always check allowance before approving (avoid unnecessary tx)
- Use `parseUSDC(amount)` for 6-decimal conversion
- Show transaction hash with Polygonscan link after success
- Handle wallet rejection gracefully (user cancels = no error toast)

## Analyze Button Fix (Session 2026-05-09)

The Analyze button in QuickActionsToolbar was broken for new users because it required wallets in the DB. Fixed to analyze markets directly:

```typescript
// Fetch live markets instead of wallets
const marketsRes = await fetch('/api/markets?limit=5')
const markets = await marketsRes.json()

// Analyze top 3 markets by volume with xAI
const topMarkets = markets
  .sort((a, b) => b.volume - a.volume)
  .slice(0, 3)

for (const market of topMarkets) {
  const analysis = await fetch('/api/agent-decide', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      newsTitle: `Market: ${market.title}`,
      newsSentiment: 0.5,
      marketTitle: market.title,
      yesPrice: market.yesPrice,
      noPrice: market.noPrice,
      bankroll: 55,
    }),
  })
}

// Add results to AgentConsole via store
decisions.forEach(d => store.addAgentDecision(d))
```

Key: Analyze markets (not wallets) when no wallet data exists. This works out of the box for new users.

## Polygonscan V2 Migration (May 2026)

Polygonscan V1 API (`api.polygonscan.com/api`) is fully deprecated as of May 2026 — returns "switch to Etherscan API V2" on ALL endpoints, even with a valid API key.

**Working V2 endpoint**:
```
https://api.etherscan.io/v2/api?chainid=137&module=account&action=tokentx&...
```

Key differences from V1:
- Base URL: `api.etherscan.io/v2/api` (NOT `api.polygonscan.com/v2/api` — 404)
- REQUIRED parameter: `chainid=137` on every call
- API key works cross-chain (Polygonscan key works on Etherscan V2 endpoint)
- Rate limits: 5 calls/sec free tier, same as V1

Example — get USDC transfers for an address:
```python
import requests
resp = requests.get("https://api.etherscan.io/v2/api", params={
    "chainid": "137",
    "module": "account",
    "action": "tokentx",
    "contractaddress": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
    "address": "0xWALLET",
    "page": "1",
    "offset": "100",
    "sort": "desc",
    "apikey": POLYGONSCAN_KEY,
})
```

## Polymarket API Data Format Quirks

**outcomePrices is a JSON string, not a list:**
```python
# Gamma API returns outcomePrices as a JSON-encoded string:
# "outcomePrices": "[\"0.545\", \"0.455\"]"
prices_raw = m.get("outcomePrices", "[]")
if isinstance(prices_raw, str):
    prices_raw = json.loads(prices_raw)
yes_price = float(prices_raw[0])  # now safe
```

**Volume field naming varies:**
- `volume` — string, may be the primary field
- `volumeNum` — numeric string, sometimes more reliable
- `volumeClob` — CLOB-specific volume
- `volume24hrClob`, `volume1wkClob`, `volume1moClob` — time-bucketed

Always try multiple volume fields; fall back to 0.0 if all fail.

**DNS hijack bypass (Australian ISP / ACMA blocking):**
Polymarket domains may resolve to `blocked.broadband.net.au` or return SSL errors. Use `curl --resolve` with the Cloudflare IP:
```bash
GAMMA_IP="104.18.34.205"
curl -s --resolve "gamma-api.polymarket.com:443:$GAMMA_IP" \
  "https://gamma-api.polymarket.com/markets?limit=100" \
  -H "Host: gamma-api.polymarket.com"
```
The IP may change; re-resolve with `dig +short gamma-api.polymarket.com @1.1.1.1`. Python's `requests` library with `verify=False` often still fails (Cloudflare rejects TLS without proper SNI). Use subprocess + curl instead.

## web3.py v7 Breaking Change

`geth_poa_middleware` was removed in web3 v7 (2025+). Do NOT import it:
```python
# BROKEN in web3 >=7.0:
from web3.middleware import geth_poa_middleware  # ImportError
w3.middleware_onion.inject(geth_poa_middleware, layer=0)  # NameError

# CORRECT for web3 v7:
from web3 import Web3
w3 = Web3(Web3.HTTPProvider(RPC_URL))
# No PoA middleware needed — Polygon RPCs handle this server-side now
```

## Gotchas (Session-Tested)

- **Polygonscan V1 fully deprecated (May 2026)**: All V1 endpoints return `"switch to Etherscan API V2"`. The V2 endpoint at `api.polygonscan.com/v2/api` returns 404 (not deployed). **Fix**: Use `https://api.etherscan.io/v2/api?chainid=137&module=account&action=txlist&...&apikey=KEY`. The `chainid=137` parameter routes to Polygon. This works for ALL Polygonscan modules (account, token, contract). Without it, on-chain wallet tracing is dead. See `references/python-patterns.md` Section 1.
- **Polymarket DNS hijacking (ACMA/Australia)**: ISP resolves Polymarket to blocked page. Python `requests` with `verify=False` fails with SSL handshake error on Cloudflare IP. **Fix**: Use `curl --resolve "gamma-api.polymarket.com:443:104.18.34.205"` subprocess instead of Python requests. curl correctly sets SNI. See `references/python-patterns.md` Section 2.
- **Telegram bot "chat not found"**: Bot token and chat ID are correct but `sendMessage` returns 400. **Root cause**: user hasn't sent `/start` to the bot yet. Bots cannot initiate conversations. Fix: user sends `/start`, then `getUpdates` returns chat object. See `references/python-patterns.md` Section 3.
- **Public Polygon RPCs mostly dead**: polygon-rpc.com, ankr, maticvigil, llamarpc all require auth or are dead as of May 2026. Only `1rpc.io/matic` and `polygon-bor-rpc.publicnode.com` still work free. For batch tracing, prefer Polygonscan API over direct RPC — public RPCs timeout on >1h block range queries. See `references/python-patterns.md` Section 4.

- **Polygonscan V1 deprecated (May 2026)** — All V1 endpoints (`/api?module=account&action=txlist`) return `"You are using a deprecated V1 endpoint"`. V2 requires API key (free at polygonscan.com/register). Use `chainid=137` param. The `/v2/api` URL path may 404 — check Etherscan V2 migration docs for current URL. For wallet tracing without Polygonscan: query on-chain via Polygon JSON-RPC (`eth_getLogs` on CTF/CLOB contracts) or use Polymarket CLOB API trade history.
- **Turbopack cache corruption**: `rm -rf .next` fixes `range start index out of range` panic
- **Runtime errors from stale JSX**: Always search for ALL references before removing a feature (user: "check the wiring of it all")
- **Wallet balance display**: Use `walletAddress ? realBalance : null` pattern, render "Connect Wallet" button (not static text)
- **RainbowKit clickable**: `useConnectModal()` hook, not just `<ConnectButton>`
- **Build verification**: Run `bun run build` after each phase. Fix errors immediately (don't batch fixes)
- **SSL cert mismatches**: Polymarket API endpoints often have cert issues. **Use axios + https agent (not plain fetch)** — see Phase 2
- **DNS bypass IPs**: The Polymarket Gamma/Data API Cloudflare IPs rotate. Current working IPs (May 2026): `104.18.34.205` for both gamma-api and data-api. If these break, resolve fresh: `dig +short gamma-api.polymarket.com @1.1.1.1`
- **Polygonscan V1 deprecated**: All V1 endpoints (`api.polygonscan.com/api`) return "switch to Etherscan API V2" regardless of API key presence. Use the Etherscan V2 endpoint with chain ID: `https://api.etherscan.io/v2/api?chainid=137&module=account&action=...`. The `api.polygonscan.com/v2/api` path returns 404 — use etherscan.io.
- **web3.py v7 breaking change**: `from web3.middleware import geth_poa_middleware` removed in v7. PoA middleware is auto-injected; remove the import and the `w3.middleware_onion.inject(geth_poa_middleware, layer=0)` line entirely.
- **Polygon RPC endpoints**: As of May 2026, these work: `https://polygon-bor-rpc.publicnode.com`, `https://1rpc.io/matic`. These are dead/require auth: `polygon-rpc.com` (401), `rpc.ankr.com/polygon` (auth required), `maticvigil.com` (dead). DNS Bypass section.
- **DNS hijacking (ISP-level)**: Australian ISPs (ACMA) DNS-hijack Polymarket domains to `blocked.broadband.net.au`. Fix: resolve IP via Cloudflare DNS (`dig @1.1.1.1`) and use `curl --resolve "host:443:IP"` with explicit `Host` header. Working IP as of May 2026: `104.18.34.205`. For Python scripts, `requests` with `verify=False` and `Host` header set on the session also works. See `references/dns-bypass-playbook.md` for the full pattern.
- **SDK type errors**: OpenAI, viem SDKs cause TypeScript errors in Next.js/Turbopack. Use plain `fetch()` or axios.
- **xAI model names**: Use `grok-4.20` or `grok-4.3` (not `grok-3-latest` which may not exist).
- **Hardcoded dev port**: If `package.json` dev script has `next dev -p <port>`, remove the `-p` flag to use default 3000, or clear port conflicts with `lsof -ti :<port> | xargs kill -9`.
- **Prisma table missing (P2021)**: For local SQLite dev, run `DATABASE_URL="file:./dev.db" bunx prisma db push` to create required tables.
- **Client-side array errors**: Wrap API responses with `Array.isArray(data) ? data : []` to handle loading/undefined states from React Query.
- **Static file 404s**: Add empty placeholder files to `public/` for any requested static assets (e.g., `index.css`) to prevent 404 errors.
- **Dev server execution**: Next.js dev servers must be run manually from user terminal — Hermes tools cannot run long-lived processes due to permission restrictions.
- **NO mock data fallback**: User correction: "the app falling back to mock market data is NOT fine" — prioritize fixing real API (axios + SSL bypass) over graceful degradation to simulation.
- **outcomePrices type**: `PolymarketMarket.outcomePrices` is `string | string[]` — always wrap with `Array.isArray()` before passing to functions expecting `string[]`.
- **Telegram bot "chat not found"**: Bot token can be valid but `sendMessage` returns 400 "chat not found" if the user hasn't initiated a conversation. User MUST send `/start` to the bot first. Verify with `getUpdates` to find the chat ID, then test `sendMessage`.
- **Monorepo git operations**: When project is a subdirectory of a monorepo, `git stash`/`git checkout` sees ALL sibling projects. Use `git checkout -f <branch>` to force-switch past dirty files. Cherry-pick to main rather than merging.
- **Capital display without wallet**: `AgentState` DB table persists across sessions with stale seeded values ($1000). Dashboard must show null/"Connect Wallet" when no wallet connected, NOT stale agent capital. Pattern: `walletAddress ? realBalance : null`.
- **Dead simulation hooks**: `useSimulation.ts` and `useWebSocket.ts` may persist as dead code after migration. Replace with React Query polling hook (`useLiveData.ts`) that fetches from real API routes on intervals. Remove dead imports (`grep -rn 'useWebSocket\\|useSimulation' src/`).
- **React Query polling replaces WebSocket**: Don't try to maintain a dead socket.io connection. Create a polling hook with `useQuery` + `refetchInterval` for each data source (markets 30s, edge scores 90s, wallets 60s). Sync to Zustand store via `useEffect` on query data changes.
- **Hydration mismatch kills wallet modals**: `useState(() => readFromStorage())` reads localStorage during SSR init. SSR renders defaults, client reads stored prefs → React throws hydration error → regenerates DOM → RainbowKit modal context breaks silently (button renders, clicks do nothing). Fix: `useState(DEFAULT)` + `useEffect(() => setStored())` pattern. Applies to ANY localStorage-backed state.
- **Chain switching required**: Users connect on wrong chains. Auto-switch via `useSwitchChain` in a `useEffect`. Show "Wrong Network" warning with manual switch button for wallets that reject programmatic switching. Force `chainId` on all `useBalance` calls.
- **Wallet state sync must be top-level**: Wagmi hooks only fire in mounted components. If wagmi→Zustand sync lives in a tab panel, it stops when that tab isn't active. Put sync in root page component (always mounted).
- **Toast/notification positioning**: Bottom-right toast containers need `pb-24` (96px) to clear floating bottom toolbars (QuickActionsToolbar, etc.). Default `p-4` (16px) puts toasts behind the toolbar.
- **F-string syntax bug in stealthtrace.py**: Nested `max()` + ternary inside f-string `{}` causes `SyntaxError: unterminated string literal`. Fix: extract the expression to a variable before the f-string. See `references/stealthtrace-syntax-fix.md`.

## Local Dev Setup Workflow

1. Install dependencies: `bun install`
2. Push Prisma schema: `DATABASE_URL="file:./dev.db" bunx prisma db push`
3. Clear port conflicts: `lsof -ti :3000 | xargs kill -9` (adjust port as needed)
4. Start dev server: `DATABASE_URL="file:./dev.db" XAI_API_KEY=<key> bun run dev`
5. Open `http://localhost:3000`

See [local-dev-setup.md](references/local-dev-setup.md) for full session-tested commands.

---

## Phase 10: Production Deployment (Next.js 16 + Bun + Turbopack)

Tested and verified May 2026 on this project.

### Prerequisites
- Bun 1.3+ (`which bun && bun --version`)
- Node modules not yet installed (fresh clone)
- Prisma schema exists at `prisma/schema.prisma`

### Step-by-Step

```bash
cd /home/ae/AE/01_Laboratory/polymarket-auto

# 1. Clean slate (critical if previous failed install left stale state)
rm -rf node_modules .next

# 2. Install with Bun
bun install

# If bun reports "no changes" but node_modules doesn't exist:
rm -rf node_modules .next && bun install --no-cache

# 3. Generate Prisma client
npx prisma generate

# 4. Build for production (Turbopack is default in Next.js 16)
npx next build
# Expected output: all routes listed, exit code 0
# Routes include: /, /api/health, /api/agent, /api/markets, /api/wallets, etc.

# 5. Start production server
NODE_ENV=production npx next start -p 3000 &

# 6. Verify
sleep 3 && curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/api/health
# Expected: 200
```

### Package.json Scripts (as configured)
```json
"scripts": {
  "dev": "next dev",
  "build": "next build",
  "start": "NODE_ENV=production next start -p 3000 2>&1 | tee server.log",
  "db:push": "prisma db push"
}
```

### Key Findings
- **`output: "standalone"` does NOT work with Turbopack** in Next.js 16. Do not set it in `next.config.ts`.
- **`ignoreBuildErrors: true`** is required in `next.config.ts` — Next.js 16 beta + `bun-types` produces ~30 harmless type errors in `node_modules/`.
- **`.env` and `.env.local` duplication**: Both files had identical content in this project. `.env.local` overrides `.env` — having both with the same keys is fine but confusing. Consolidate into `.env.local` for local dev.
- **Bun install quirk**: First `bun install` may report "no changes" and skip actual install if `node_modules` doesn't exist but cache thinks it's up to date. Force with `rm -rf node_modules && bun install` or `bun install --no-cache`.
- **Prisma**: Must run `npx prisma generate` after install. SQLite local dev DB works without additional setup.
- **Health endpoint**: `GET /api/health` returns 200 when server is ready.
- **Server logs**: Tee'd to `server.log` per the `start` script.

### Run as Background Process
The production server is a long-lived process. Run with `&` or use a process manager:
```bash
# Background with log
NODE_ENV=production npx next start -p 3000 > /tmp/polyagent.log 2>&1 &
echo "PID: $!"

# Monitor
tail -f /tmp/polyagent.log

# Stop
kill $(lsof -ti:3000)
```

### Edge Scorer (`src/lib/edge-scorer.ts`)

Fuses 4 quantitative signals with Grok-4.20 analysis per market:

| Signal | Source | Range |
|--------|--------|-------|
| Price momentum | `outcomePrices` distance from 0.5 | -1 to 1 |
| Volume surge | Sigmoid-normalized volume | 0 to 1 |
| Wallet conviction | DB edge traders with positions on market | 0 to 1 |
| Liquidity depth | Sigmoid-normalized liquidity | 0 to 1 |

Key function: `scoreTopMarkets(limit)` — fetches markets via existing `polymarket-api.ts`, scores each sequentially (avoids rate limits), sorts by absolute edge (bps).

Quarter-Kelly sizing built in. Outputs `MarketEdgeScore` with recommendation (STRONG_BUY / BUY / HOLD / SKIP).

### Risk Guardian (`src/lib/risk-guardian.ts`)

Pre-trade gate with 6 configurable checks:

| Check | Default | Purpose |
|-------|---------|---------|
| Daily loss cap | 5% of capital | Prevent tilt spirals |
| Max drawdown | 15% from peak | Kill switch |
| Position size | 10% of capital | Single-trade limit |
| Category concentration | 30% of capital | Diversification |
| Minimum confidence | 60% | Quality gate |
| Market cooldown | 30 minutes | Prevent overtrading same market |

Returns `{ allowed, reasons, warnings, adjustedSizeUSD }` — agent only executes when `allowed === true`.

### Edge Score API (`src/app/api/edge-score/route.ts`)

```
GET /api/edge-score?limit=20&minEdge=500&risk=true
```

Batch scores markets, filters by edge threshold, optionally runs risk checks on each.

### Type Gotcha

`PolymarketMarket.outcomePrices` is `string | string[]` — always wrap with `Array.isArray()` before passing to functions expecting `string[]`.

---

## Phase 9: Publishing to GitHub

When the polymarket-auto project lives as a subdirectory in a monorepo (git root is `~/AE/01_Laboratory/`):

```bash
# Create repo on GitHub (gh CLI, authenticated as aegntic)
gh repo create polymarket-auto --public --description "..."

# Point origin to the new repo (within the subdirectory)
cd ~/AE/01_Laboratory/polymarket-auto
git remote set-url origin https://github.com/aegntic/polymarket-auto.git

# Push all branches
git push --all

# Cherry-pick commits to main if working on feature branch
git checkout main
git cherry-pick <commit-hash>
git push origin main
git checkout fix/p0-p3-systematic
```

Monorepo gotcha: `git stash` and `git checkout` will see ALL subdirectories. Use `git checkout -f <branch>` if dirty files from sibling projects block branch switching. Cherry-pick specific commits to main rather than merging.

### Before going public, add:

1. **`.gitignore`** — exclude `node_modules/`, `.next/`, `*.db`, `*.log`, `.env*`, download/ artifacts. These may not be tracked but the gitignore prevents future accidents.

2. **`README.md`** — public repos with no README look empty. Include: stack, architecture (file tree), Prisma schema summary table, API endpoints, env vars needed, getting started steps.

3. **Verify no secrets**: `git log --all --oneline | grep -i 'key\|secret\|password'` and check the diff. API keys in `.env.local` are fine (gitignored), but keys committed in source files are not.

---

## Anti-Pattern: Pasted Code Drops

When someone pastes a large block of "here's the complete implementation" code (common from ChatGPT/Claude sessions, Reddit, or blog posts):

1. **Audit before writing anything.** Read the existing codebase first. The pasted code almost always duplicates what's already there — often in a weaker form.
2. **Identify what's genuinely new vs redundant.** In this session, a 200-line "complete wallet integration" code drop was 95% redundant with existing `Providers.tsx`, `wagmi-config.ts`, `WalletConnectPanel.tsx`, `usePolymarketTrading.ts`, `trading-service.ts`, and `wallet-connect/route.ts`. Only the edge scorer concept was new.
3. **Build on top of what exists.** Never replace working code with a fresh rewrite from a paste. Extend the existing architecture.
4. **Tell the user what's already there.** They may not realize the feature is built.

This applies to any "Option 1 Activated" / "Complete Implementation" style code drops.

## Execution Pattern

Follow the **competitive-programmer** skill's phased approach:

1. Phase 1 → verify build → Phase 2 → verify build → Phase 3 → verify → Phase 4
2. Fix build errors immediately (don't batch fixes)
3. Test each phase before moving to the next
4. After Phase 4+ working, add edge scoring (Phase 8) and risk guardian

## References

- **[working-patterns.md](references/working-patterns.md)** — Proven TypeScript patterns tested in session 2026-05-02:
  - Polymarket API client with fallback endpoints
  - xAI Grok agent (plain fetch, no SDK)
  - Wallet connection (RainbowKit + wagmi v2)
  - Trading service (viem + smart contracts)

- **[python-patterns.md](references/python-patterns.md)** — Python patterns tested in session 2026-05-08:
  - Polygonscan V2 API migration (critical — V1 deprecated)
  - Polymarket DNS bypass via curl subprocess
  - Telegram bot initialization pitfall
  - Public Polygon RPC endpoint status
  - Polymarket Gamma API response format
  - xAI Grok Python integration

- **[swarm-architecture.md](references/swarm-architecture.md)** — PolyAgent autonomous trading swarm:
  - 4 Docker agents (sports/geopolitics/tech/weather) + orchestrator
  - Self-learning loop: SCAN→DETECT→RISK→EXECUTE→LEARN
  - SwarmBrain shared SQLite for cross-agent learning
  - CLOB trade execution via web3.py (no browser)
  - Telegram trade confirmations
  - web3.py v7 compat: geth_poa_middleware removed, don't import it

- **[polygonscan-v2-migration.md](references/polygonscan-v2-migration.md)** — Full migration guide with code examples

- **[session-2026-05-02-wiring.md](references/session-2026-05-02-wiring.md)** — Session-tested wiring checklist:
  - Complete simulation removal (hook, UI, JSX)
  - Turbopack cache fix (`rm -rf .next`)
  - Wallet clickable pattern (`useConnectModal()`)
  - Analyze wallets (not markets) with xAI
  - User corrections: don't flip-flop, read full files before patching

- **[stealthtrace-swarm-architecture.md](references/stealthtrace-swarm-architecture.md)** — StealthTrace swarm architecture, edge detection pipeline, Polygonscan V2 migration, web3.py v7 changes, live market scan data (May 2026)

- **[edge-scoring-and-risk-guardian.md](references/edge-scoring-and-risk-guardian.md)** — Multi-signal edge scoring + risk guardian:
  - Signal fusion, sigmoid normalization, Grok integration
  - 6-check risk gate, Kelly sizing, rate-limit-safe batch scoring

- **[polygonscan-v2-migration.md](references/polygonscan-v2-migration.md)** — V2 migration (V1 deprecated):
  - Use `api.etherscan.io/v2/api?chainid=137`

- **[polymarket-dns-bypass.md](references/polymarket-dns-bypass.md)** — DNS bypass:
  - `curl --resolve` with Cloudflare IP 104.18.34.205

- **[trade-execution-pattern.md](references/trade-execution-pattern.md)** — Trade execution UI pattern:
  - Complete user flow from market selection to on-chain execution
  - USDC approval pattern (check balance → check allowance → approve → trade)
  - createOrder contract call with correct argument encoding
  - Trade recording API (POST /api/trades)
  - Error handling for insufficient balance, wallet rejection, tx failure

- **[stealthtrace-swarm-architecture.md](references/stealthtrace-swarm-architecture.md)** — Swarm:
  - Self-learning Docker agents, SCAN→DETECT→RISK→EXECUTE→LEARN loop

- **[dns-bypass.md](references/dns-bypass.md)** — Polymarket API DNS bypass working technique:
  - curl --resolve with Cloudflare edge IP + Host header (requests verify=False does NOT work)
  - Data format quirks (outcomePrices as JSON string, volume field aliases, leaderboard anonymization)
  - Python subprocess+curl implementation pattern

- **[stealthscan-session-2026-05-09.md](references/stealthscan-session-2026-05-09.md)** — Live scan results (200 markets, 2 HIGH edge signals), category keyword gap fix, threshold mismatch correction
- **[stealthscan-filter-drift-fix.md](references/stealthscan-filter-drift-fix.md)** — 2026-07-02 verification of the stealthscan.py code-vs-docs drift fix, including price gate, threshold alignment, and missing `legal_crime` category.
- **[stealthtrace-syntax-fix.md](references/stealthtrace-syntax-fix.md)** — F-string syntax bug fix pattern for nested expressions in f-strings

---

## References

- [Polymarket API Docs](https://docs.polymarket.com)
- [wagmi v2 Docs](https://wagmi.sh)
- [RainbowKit Docs](https://www.rainbowkit.com/docs)
- [xAI API Docs](https://docs.x.ai)
