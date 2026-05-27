---
name: nextjs-web3
description: Integrate Web3 wallets, trading, and live APIs into Next.js applications. Covers wallet connection (RainbowKit/wagmi), smart contract interaction (viem), API client creation, and production migration from simulation to real data.
version: 1.0.0
author: Hermes Apollo
license: MIT
metadata:
  hermes:
    tags: [nextjs, web3, wallet, trading, wagmi, viem, rainbowkit]
    related_skills: [competitive-programmer, writing-plans]
---

# Next.js Web3 Integration

Use this skill when converting a Next.js app to use real Web3 wallets, live APIs, and on-chain trading.

## When To Use

- Adding wallet connection to Next.js apps (RainbowKit, wagmi)
- Integrating with smart contracts (viem)
- Migrating from simulation mode to production with real APIs
- Creating API clients for Web3 platforms (Polymarket, OpenSea, etc.)

## Phase-Based Migration Pattern

Follow this sequence for simulation → production migrations:

### Phase 1: Wallet Connection
1. Install dependencies: `bun add wagmi viem @rainbow-me/rainbowkit`
2. Create wagmi config (NO JSX in config files — Turbopack strict parsing)
3. Update `layout.tsx` or `Providers.tsx` to wrap with `WagmiProvider` + `RainbowKitProvider`
4. Update store with `walletAddress`, `walletBalance`, `setWalletConnection`
5. Replace manual wallet UI with RainbowKit's `ConnectButton`

### Phase 2: API Integration
1. Create typed API client with error handling + graceful fallbacks
2. Create React Query hooks (`useQuery` + `useQueryClient`)
3. Update API routes to fetch from live APIs instead of simulation
4. Normalize external API data to internal store interfaces

### Phase 3: Trading/Smart Contracts
1. Create trading service using viem (`getContract`, `parseAbi`)
2. Handle USDC approval flow before trades
3. Map outcomes to contract format (YES/NO → 1/0)
4. Add transaction status tracking in UI

### Phase 4: AI Agents (Optional)
1. Use existing LLM SDKs (`z-ai-web-dev-sdk`, OpenAI, etc.)
2. Create agent framework with base class + orchestrator
3. Store agent decisions with reasoning

## Critical Pitfalls

### Turbopack JSX Parsing
Turbopack is strict about JSX. **Config files must not contain JSX.**
```typescript
// ❌ WRONG — JSX in config file
export function WagmiWrapper({ children }: { children: React.ReactNode }) {
  return <WagmiProvider config={config}>{children}</WagmiProvider>
}

// ✓ CORRECT — Pure config, JSX in separate component
export const config = createConfig({ chains: [polygon], transports: { [polygon.id]: http() } })
```

### wagmi v2 / RainbowKit Config
- RainbowKit provides `getDefaultConfig` from `@rainbow-me/rainbowkit` — use it for WalletConnect support:
  ```typescript
  import { getDefaultConfig } from '@rainbow-me/rainbowkit'
  export const config = getDefaultConfig({
    appName: 'My App',
    projectId: process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID!,
    chains: [polygon],
    ssr: true,  // Critical for Next.js SSR
  })
  ```
- Raw wagmi `createConfig` works but misses WalletConnect protocol integration
- No `queryClient` in wagmi v2 — import from `@tanstack/react-query` directly
- `useAccount`, `useBalance`, `useDisconnect` from `wagmi`
- `WagmiProvider` wraps with `config` prop

### Hydration Mismatch Breaks RainbowKit Modals (Critical)

When `useState` initializes from `localStorage`, SSR renders defaults while client reads stored prefs — causing a hydration mismatch. React regenerates the DOM tree on the client, which can **silently break RainbowKit's modal context chain**. The wallet connect button renders but does nothing on click. No visible error — just dead button.

**Symptoms**: "Connect Wallet" button appears, clicks do nothing. Browser console shows `Hydration failed because the server rendered HTML didn't match the client` with `data-card-style` or similar attribute diffs.

**Root cause**: Any hook that reads localStorage in `useState(init)` (not `useEffect`):
```typescript
// ❌ WRONG — reads localStorage during init, SSR vs client mismatch
function initSettings() { return readFromStorage() }
const [settings, setSettings] = useState(initSettings)

// ✓ CORRECT — always start with defaults, sync from localStorage in effect
const [settings, setSettings] = useState(DEFAULT_SETTINGS)
useEffect(() => {
  const stored = readFromStorage()
  if (stored) setSettings(stored)
}, [])
```

This applies to ANY client state sourced from localStorage/sessionStorage: theme prefs, card styles, filter selections, wallet addresses cached locally. All must use the effect-sync pattern, not init-time reads.

### fetch() in API Routes
The `next` property in `fetch()` options is **Next.js-specific** and causes TypeScript errors in non-page files:
```typescript
// ❌ WRONG — 'next' doesn't exist in RequestInit
fetch(url, { next: { revalidate: 30 } })

// ✓ CORRECT — Use standard options
fetch(url, { cache: 'default', signal: controller.signal })
```

### SSL Certificate Issues
For APIs with hostname mismatch (common in crypto):
```typescript
// Handle gracefully — return empty array to trigger simulation fallback
catch (error: any) {
  console.error('[API] Error:', error?.message || error)
  return [] // Triggers simulation mode in UI
}
```

### TypeScript Errors in Store
When adding new state to Zustand store:
1. Add to interface (`DashboardStore`)
2. Add initial state in `create()`
3. Add implementation function
4. Verify with `bun run build` (skip type checking for pre-existing errors)

### Database & API Routes
- **Prisma default state**: API routes should `db.model.create()` if no record exists (not return 404). Keeps app structure intact.
- **Capital base**: User specified $50 USDC + $5 POL = $55 starting capital for Polymarket trading.
- **SQLite for dev**: Use `DATABASE_URL="file:./dev.db"` — simple, no PostgreSQL needed.
- **Prisma tables**: Run `bunx prisma db push` after schema changes to create tables.

### Simulation Mode Removal
Apps may have simulation fallbacks (`useSimulation` hook, `simulationActive` state):
1. Remove `simulationActive` state from `useWebSocket.ts` entirely (including all `setSimulationActive()` calls in socket handlers)
2. Remove "SIM MODE" / "LIVE" badges from UI components (QuickActionsToolbar, page.tsx)
3. Update dashboard to show "Connect Wallet" when `walletAddress` is null
4. **Atomic change**: Read full files before patching — don't toggle between approaches (user: "you have removed important things just now")

### Wallet Connection UX
Don't bury wallet connect in metric cards or tab panels. Use a dedicated header `WalletMenu` dropdown component (see "Wallet Menu UX Pattern" above). Inside it, use `useConnectModal` from RainbowKit:
```typescript
import { useConnectModal } from '@rainbow-me/rainbowkit'
const { openConnectModal } = useConnectModal()
// Call openConnectModal() from a clearly visible button
```
The metric card for "Current Capital" should show `--` when disconnected, not a connect button.

### Turbopack Cache Corruption
If you see `range start index X out of range for slice of length Y`:
```bash
rm -rf .next
bun run dev  # Clean rebuild
```

### xAI Model Version
User explicitly specifies `grok-4.20` (not grok-3 or grok-2). Use OpenAI-compatible API:
```typescript
model: 'grok-4.20',  // User-specified version
```

### Balance Not Showing After Connect

Three independent causes, each must be addressed:

**1. Zustand merge logic traps `undefined`**: If `useBalance` returns `undefined` and you pass that to `setWalletConnection(address, undefined)`, the store's merge logic (`balance !== undefined ? balance : state.walletBalance`) keeps the old null value forever. Pass `0` instead:
```typescript
useEffect(() => {
  if (isConnected && address) {
    const bal = usdcBalance ? parseFloat(usdcBalance.formatted) : 0
    setWalletConnection(address, bal)
  } else {
    setWalletConnection(null)
  }
}, [isConnected, address, usdcBalance, setWalletConnection])
```

**2. Explicit RPC transport required**: `getDefaultConfig` without `transports` may use a rate-limited public RPC that silently fails (returns undefined instead of throwing):
```typescript
import { http } from 'wagmi'
import { polygon, mainnet } from 'wagmi/chains'
import { getDefaultConfig } from '@rainbow-me/rainbowkit'

export const config = getDefaultConfig({
  appName: 'My App',
  projectId: process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID!,
  chains: [polygon, mainnet],  // Include base chains for switching
  transports: {
    [polygon.id]: http('https://polygon-bor-rpc.publicnode.com'),
    [mainnet.id]: http('https://eth.llamarpc.com'),
  },
  ssr: true,
})
```

**3. Force chainId on balance queries**: If the wallet is on Ethereum but your app needs Polygon balances, `useBalance` without `chainId` queries the wallet's current chain. Always specify the target chain:
```typescript
const { data: usdcBalance } = useBalance({
  address,
  token: USDC_CONTRACT,
  chainId: 137,  // Force Polygon regardless of wallet's current chain
})
```
This applies to ALL `useBalance` calls in the app -- page.tsx sync, WalletMenu, WalletConnectPanel.

### Wallet State Sync Must Be Top-Level (Critical)

Wagmi hooks (`useAccount`, `useBalance`) only fire inside mounted components. If you sync wagmi state to Zustand/Redux inside a tab-panel component, the sync **stops when that tab isn't active**.

**Symptoms**: User connects wallet via header button. Modal closes. UI shows no address, no balance. Works only if user navigates to the tab containing the sync component.

**Fix**: Put the wagmi→store sync in the root page component (always mounted):
```typescript
// In root page/layout (always mounted, not inside any tab):
const { address, isConnected } = useAccount()
const { data: usdcBalance } = useBalance({ address, token: USDC_ADDRESS })
const setWalletConnection = useStore(s => s.setWalletConnection)

useEffect(() => {
  if (isConnected && address) {
    setWalletConnection(address, usdcBalance ? parseFloat(usdcBalance.formatted) : undefined)
  } else {
    setWalletConnection(null)
  }
}, [isConnected, address, usdcBalance, setWalletConnection])
```

### Chain Switching (Critical for Multi-Chain Apps)

When your app targets a specific chain (e.g., Polygon for Polymarket) but users connect wallets on other networks (Ethereum, etc.), you need chain switching.

**1. Multi-chain config**: List all chains users might come FROM plus your target chain:
```typescript
chains: [polygon, mainnet],
```

**2. Auto-switch on connect**: Detect wrong chain and switch automatically:
```typescript
import { useSwitchChain } from 'wagmi'
import { polygon } from 'wagmi/chains'

const { switchChain, isPending: switchingChain } = useSwitchChain()
const isWrongChain = isConnected && chainId !== polygon.id

useEffect(() => {
  if (isConnected && chainId && chainId !== polygon.id && switchChain) {
    switchChain({ chainId: polygon.id })
  }
}, [isConnected, chainId, switchChain])
```

**3. Manual switch UI**: Auto-switch can fail (some wallets reject programmatic switches). Show a "Wrong Network" warning with a manual button:
```typescript
{isWrongChain && (
  <button onClick={() => switchChain?.({ chainId: polygon.id })}>
    Switch to Polygon
  </button>
)}
```

**4. Chain badge in trigger**: Show current chain in the header button so users always know their network:
```typescript
const chainLabel = chainId === polygon.id ? 'Polygon' : chainId === 1 ? 'Ethereum' : `Chain ${chainId}`
```

**5. Force chainId on all queries**: Even on wrong chain, balance queries should target the app's chain. See "Force chainId on balance queries" above.

### Wallet Menu UX Pattern

User expects wallet connect/disconnect in a **header dropdown menu** (top-right), not buried in:
- Metric card buttons (hard to find)
- Tab-panel components (hidden when tab isn't active)
- Small text links

Build a `WalletMenu` component with:
- Trigger: green dot + truncated address (connected) or wallet icon + "Connect" (disconnected)
- Trigger shows chain badge (e.g., "Polygon" purple, "Ethereum" blue) and wrong-chain warning icon (yellow triangle)
- Dropdown: connect button (fires `openConnectModal()`), address + copy, chain indicator + wrong-network warning with manual switch, USDC/POL balances, Polygonscan link, disconnect
- Use `useConnectModal` from RainbowKit for the connect action
- Use `useDisconnect` from wagmi for disconnect
- Use `useSwitchChain` from wagmi for chain switching
- Animate with framer-motion `AnimatePresence`
- Outside-click close via `useEffect` + `ref` + `mousedown` listener

### Wallet State Pattern
```typescript
// Show "--" or nothing when disconnected, real balance when connected
const displayCapital = walletAddress
  ? (walletBalance ?? liveCapital ?? agent?.currentCapital ?? null)
  : null
```

### xAI grok-4.20 Integration
User specified `grok-4.20` (not grok-3 or grok-2). Use OpenAI-compatible API with fetch (SDK causes TypeScript errors):
```typescript
const response = await fetch('https://api.x.ai/v1/chat/completions', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${XAI_API_KEY}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'grok-4.20',
    messages: [{ role: 'user', content: prompt }],
    response_format: { type: 'json_object' },
  }),
})
```

### Dev Server Pitfalls
- **Port conflicts**: `lsof -ti :PORT 2>/dev/null | xargs -r kill -9`
- **index.css 404**: Next-auth may request `/index.css`. Fix: `touch public/index.css`
- **package.json ports**: Remove hardcoded `-p PORT` in `dev` script — use default 3000
- **Next.js dev server can't run in Hermes tools** (long-lived process restriction). User must run from their own terminal:
  ```bash
  cd /path/to/project
  DATABASE_URL="file:./dev.db" XAI_API_KEY=key bun run dev
  ```

### Array Guards
`useMemo` with `.filter()` needs `Array.isArray()` check:
```typescript
// ❌ WRONG — crashes when data is undefined
const edgeCount = wallets?.filter(w => w.isEdgeTrader).length ?? 0

// ✓ CORRECT
const edgeCount = Array.isArray(wallets) ? wallets.filter(w => w.isEdgeTrader).length : 0
```

### User Corrections (2026-05-02)
- "you have removed important things just now" — When patching multiple files in sequence, ensure previous good work isn't overwritten. Read full file before patching, not just offset/limit views.
- "default state when database is empty should be [ connect wallet ]" — Don't show mock data like `4237.5`. Show "Connect Wallet" until wallet is connected.
- User expects wallet balance to reflect reality after connection, not mock data.

## Anti-Pattern: Code Drop Auditing

When someone pastes "complete implementation" code for wallet/API/trading integration:

1. **Read existing code first.** Use `cat` / `find` / `grep` to map what's already built. Pastes from AI chats, tutorials, and blog posts almost always duplicate existing functionality in a weaker form.
2. **Identify only what's genuinely new.** Respond with a clear summary: "Here's what's already there" and "Here's what the pasted code would add that's useful."
3. **Never replace working code with a paste.** Extend existing architecture. If a paste would overwrite `Providers.tsx`, `wagmi-config.ts`, hooks, and API routes that are already wired — skip the duplication and add only the missing pieces.

This prevents regression from well-intentioned "helpful" code that undoes session-tested wiring.

## Verification Steps

After each phase:
```bash
cd /path/to/project
bun run build 2>&1 | tail -30
# Should see: "✓ Compiled successfully"
```

After wallet integration:
- Connect MetaMask/Phantom
- Verify address shows in UI
- Check USDC balance on Polygon

After API integration:
- Markets load from live API
- Fallback to simulation when API fails

## Common Patterns

### Wallet Menu Dropdown Component
See `references/wallet-menu-component.md` for the full header dropdown pattern with connect/disconnect, balances, and outside-click close.

### RainbowKit Clickable Wallet
See `references/rainbowkit-clickable-wallet.md` for making "Connect Wallet" clickable with `useConnectModal`.

### wagmi Config (Polygon)
```typescript
import { http, createConfig } from 'wagmi'
import { polygon } from 'wagmi/chains'

export const config = createConfig({
  chains: [polygon],
  transports: {
    [polygon.id]: http(),
  },
})
```

### Polymarket API Client
See `references/polymarket-api-pattern.md` for full example.

### viem Trading Service
See `references/viem-trading-pattern.md` for contract interaction pattern.

## Next.js 16+ Notes
- Uses Turbopack by default (`next dev --turbopack`)
- Strict about JSX in non-component files
- API routes are dynamic by default (`ƒ` in build output)
