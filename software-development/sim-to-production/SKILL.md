---
name: sim-to-production
description: Convert simulation/demo apps to production-ready with real wallet connections, live API integration, and real data sources. Covers Web3 wallet integration, API client creation, and phased production rollout.
version: 1.0.0
author: Hermes Apollo
license: MIT
metadata:
  hermes:
    tags: [web3, wallet-integration, api-integration, production-ready, nextjs]
    related_skills: [competitive-programmer, writing-plans, verification-before-completion, android-production-hardening]
---

# Sim-to-Production Conversion

## When To Use

Use this skill when converting a simulation/demo app to production with:
- Real wallet connections (MetaMask, WalletConnect, etc.)
- Live API data instead of mocked/simulated data
- Real transaction execution (not simulated trades)
- Production-grade error handling and fallbacks

Examples:
- Converting a demo trading dashboard to use real Polymarket API + wallet
- Upgrading a simulated DeFi interface to execute real transactions
- Replacing mock data generators with live API clients

## Operating Rules

1. **Phased execution**: Never convert everything at once. Start with wallet connection, then API, then trading.
2. **Maintain fallback**: Keep simulation mode as fallback when APIs/wallets are unavailable.
3. **Verify each phase**: Build must pass after each phase. Test wallet connect, API calls, etc.
4. **Use established libraries**: wagmi/RainbowKit for wallets, React Query for API caching.

## Default Execution Loop

1. **Analyze current architecture**: Identify simulation sources, mock data, fake trades.
2. **Create conversion plan**: Phases with clear success criteria (see Plan Template below).
3. **Phase 1: Wallet Infrastructure**: Install deps, configure chains, wrap app with providers.
4. **Phase 2: API Integration**: Create API clients, hooks with React Query, replace sim data.
5. **Phase 3: Real Execution**: Connect wallet signing, contract interactions, transaction handling.
6. **Phase 4: Production Hardening**: Error handling, monitoring, environment config.

## Plan Template

Create `PLAN.md` with:

```markdown
# Sim-to-Production: {Project Name}

## Current Architecture
- Simulation layer: {files/functions generating fake data}
- State management: {Zustand/Redux/Context}
- UI framework: {Next.js/React, component library}

## Phases

### Phase 1: Wallet Connection
**Goal**: Enable real wallet connection
1. Install deps: `bun add wagmi viem @rainbow-me/rainbowkit`
2. Create wagmi config (chain: Polygon/mainnet/etc.)
3. Wrap app with providers in layout/Providers component
4. Update store with walletAddress, walletBalance
5. Update WalletConnectPanel to use RainbowKit ConnectButton
**Verify**: `bun run build` passes, wallet connect button appears

### Phase 2: Live API Integration
...

### Phase 3: Real Trading/Execution
...

## Edge Cases
- Wallet not connected: Show connect prompt, disable trading
- API downtime: Fallback to simulation mode
- Transaction failures: Show error, allow retry
```

## Gotchas

- **Wrong target**: Verifying you're working on the right repo/component before starting (see `competitive-programmer` pitfall).
- **AI-generated "additions" duplication**: Before accepting any AI-suggested code additions, audit what already exists. AI frequently proposes adding files/features that duplicate 80%+ of existing code. Check for existing: API clients, wallet hooks, trading services, provider wrappers. Read every file in the target area first.
- **Provider nesting**: WagmiProvider must wrap RainbowKitProvider, both inside QueryClientProvider.
- **Simulation fallback**: Keep sim mode when `!isConnected` or API fails. Don't remove until phase complete.
- **Store updates**: Add wallet state to store, initialize in provider, sync on connect/disconnect.
- **Prisma env file**: Prisma CLI does NOT read `.env.local` — only `.env`. Symlink: `ln -sf .env.local .env` in project root before running `prisma db push` or `prisma migrate`.
- **Next.js dev port conflicts**: Chrome keeps TCP connections open to port 3000. Use `fuser -k 3000/tcp` to force-free. Also remove stale `.next/dev/lock` file. Consider using PORT=3001 to avoid browser connection caching.
- **Git root confusion in monorepos**: When project is a subdirectory in a monorepo git root, `git remote` operations affect the whole repo. File paths in commits will be `polymarket-auto/src/...` not `src/...`. Branch operations like `git checkout` can be blocked by modified files in sibling directories — use `git checkout -f` when safe.
- **Contract address truncation**: AI-generated contract addresses are frequently truncated (38-39 hex chars instead of 40). ALWAYS validate: a valid EVM address is exactly 42 characters (`0x` + 40 hex digits). Verify against chain explorers or official docs before using.
- **Dead code audit before replacement**: Before replacing simulation/WebSocket layers, grep for all imports and usages. Simulation code often persists as dead imports even after being "removed" — `useSimulation` was imported in `useWebSocket.ts` but never called. Check: `grep -rn 'useSimulation\|useWebSocket' src/`.
- **Hydration mismatch silently breaks wallet modals**: If the app reads localStorage in `useState(init)`, SSR renders defaults while client reads stored prefs. The resulting hydration mismatch causes React to regenerate the DOM, which breaks RainbowKit's modal context. The connect button renders but clicks do nothing — no visible error. Fix: always init with defaults, sync localStorage in `useEffect`. Applies to any client state from localStorage/sessionStorage: themes, card styles, filters, cached wallets.
- **Balance `undefined` vs `0` in store sync**: When syncing wagmi balance to Zustand, pass `0` not `undefined` when balance hasn't loaded. The store pattern `balance !== undefined ? balance : state.walletBalance` means `undefined` never updates the store — it keeps `null` forever.
- **CSS animation speed with CSS variables is unreliable**: `calc(var(--anim-speed, 1) * 60s)` for ticker/marquee animations can appear too fast despite large values. The `--anim-speed` multiplier interacts badly with content width. Prefer hardcoded durations (e.g. `animation: ticker-scroll 600s linear infinite`) for user-facing scrolling elements. User explicitly complained "still too fast" at 180s — had to go to 600s.
- **Next.js 16 + Turbopack + Bun: standalone output is broken**: `output: "standalone"` in next.config.ts does NOT produce a working `.next/standalone/server.js` when using Turbopack. The `next start` command then fails with "does not work with output: standalone". Fix: remove `output: "standalone"` from next.config.ts, simplify build to `"build": "next build"`, and start with `"start": "NODE_ENV=production next start -p 3000"`.
- **Port 3000 stuck after dev server killed**: `next-server` child processes often survive `kill` of the parent `next dev` process. Use `ss -tlnp | grep 3000` to find the actual PID, then `kill -9 <pid>`. `lsof -ti:3000` may not catch all of them. The `next-server` process holds the port, not the `node next dev` wrapper.
- **Production UI cleanup checklist**: When shipping, remove: MatrixRain/particle backgrounds, scanline/grid CSS overlays, glow-divider decorative elements, header-gradient lines, hardcoded fake stats in footers ("10,000 wallets scanned"), component-count brags ("35 Components"), and any `animate-pulse` on decorative elements. These are all demo-era tells.
- **API routes can be fake data sources too**: Simulation isn't limited to frontend components. API routes can also generate hardcoded fake data — e.g. a `/api/performance` route that returns `Math.exp()` growth curves from $25 to $4237 with sinusoidal noise. Audit ALL API routes for hardcoded arrays, seeded PRNGs, and math-generated "performance" data. Replace with real DB queries. The pattern to watch for: any route that generates data using `Math.random()`, `Math.sin()`, `Math.exp()` for business data, or has hardcoded start/end values like `startCapital = 25, endCapital = 4237`.
- **Charts coupled to fake data have hardcoded milestones**: When a chart component has a `MILESTONES` array like `[{capital: 4237, label: '169x'}]`, it's coupled to fake API data. Remove these when replacing the data source. The chart should derive all reference points from real data or show none.
- **Onboarding for production dashboards**: When no wallet/data is connected, show a getting-started component instead of empty charts. Use localStorage to persist dismissal. Show step-by-step onboarding (Connect → Scan → Analyze → Trade). Include wallet connected badge when applicable. Keep it dismissible with X button and "Got it" action.
- **Git embedded repo problem**: When sibling directories contain their own `.git` folders, `git add -A` fails with "adding embedded git repository" errors. Always use targeted `git add <specific files>` instead of `git add -A` in projects with this structure.
- **node_modules type errors are expected**: wagmi v3 + viem v2 + ox produce hundreds of type errors in `node_modules/`. These do NOT affect the Next.js build. Filter them: `npx tsc --noEmit 2>&1 | grep '^src/'` to see only your code's errors.
- **AI code suggestions often duplicate existing code**: When an AI (or user pasting AI output) suggests adding new files, ALWAYS audit what exists first. In this session, a pasted "complete implementation" would have duplicated `polymarket-api.ts` (client), `agent-decide/route.ts` (Grok scoring), and existing types. Only add the delta.
- **Trade execution: use existing hooks, don't inline contract calls**: When adding trade UI, check for existing trading hooks first (e.g., `usePolymarketTrading`). These hooks already handle USDC allowance checking, approval, and CLOB order placement with the correct ABI. Don't duplicate this logic inline in components — it will likely use a wrong ABI. The pattern: `const { buyYes, buyNo, isReady } = usePolymarketTrading()` then call `await buyYes(marketId, price, size)`.
- **Analyze button should not require wallets**: The "Analyze" or "Scan" button in the toolbar should fetch live markets directly and send them to the LLM for analysis. It should NOT require wallets in the DB first — new users have zero wallets. Fetch markets → sort by volume → analyze top 3 → add results to Agent Decision store → show toast.
- **Onboarding must be fullscreen overlay**: The getting-started component must use `fixed inset-0 z-50` to cover the entire dashboard, not render inline above tab content. Otherwise users see empty/broken charts below the onboarding card.
- **wagmi v3 useBalance API change**: In wagmi v3, `useBalance` returns `{ data: { value: bigint, decimals: number, symbol: string } }`. The old `formatted` property no longer exists. The `token` parameter is now `contract`. Fix: `useBalance({ address, contract: '0x...' as \`0x\${string}\`, chainId: 137 })` and read balance as `parseFloat(data.value.toString()) / Math.pow(10, data.decimals)`. Search ALL files for `.formatted` and `token:` in useBalance calls when upgrading wagmi.
- **Multi-wallet ethereum proxy**: When multiple wallet extensions (MetaMask, Rainbow, etc.) are installed, they all try to set `window.ethereum`, causing `Cannot redefine property: ethereum`. Add a proxy script in `<head>` that collects all providers into an array and returns the first one. Also add a React error boundary that catches this specific error and shows a helpful "disable duplicate extensions" message. The proxy: `Object.defineProperty(window, 'ethereum', { get: () => providers[0], set: (v) => { if (!providers.includes(v)) providers.push(v) } })`.
- **Accidental import removal during multi-patch sessions**: When doing many patches to the same file, a later patch can remove an import that an earlier patch added. After EVERY patch to a file, re-read the import section to verify nothing was lost. If build fails with `ReferenceError: X is not defined`, an import was likely removed. Common pattern: patch A adds `import { ToastNotificationSystem }`, patch B rewrites the import block and accidentally drops it.
- **Port freeing with fuser**: `fuser -k 3000/tcp` is the most reliable way to free a port. `lsof -ti:3000 | xargs kill -9` may miss child processes. The `next-server` child process often survives the parent kill. After killing, verify with `ss -tlnp | grep 3000`.
- **Clean rebuild after import errors**: If the build fails with `ReferenceError: X is not defined` during prerendering, a server component import is broken. Fix the import, then do a full rebuild (`npm run build`). The `.next` cache can stale-reference old chunks. Don't just restart the server — rebuild.

## Capital Display Without Wallet Connection

When no wallet is connected, the dashboard must NOT show fake capital from agent DB state. The `AgentState` table persists across sessions and may contain stale seeded values ($1000, etc.) that display as real money to the user.

Correct pattern in page component:
```typescript
// Capital only visible when wallet connected
const displayCapital = walletAddress
  ? (walletBalance ?? liveCapital ?? agent?.currentCapital ?? null)
  : null

// JSX: show connect button when no capital
{displayCapital !== null ? (
  <AnimatedCounter value={displayCapital} prefix="$" />
) : (
  <button onClick={() => openConnectModal()}>Connect Wallet</button>
)}
```

If capital displays incorrectly, reset DB: `sqlite3 prisma/dev.db "UPDATE AgentState SET capitalBase=25, currentCapital=25"`

## Design Quality

When doing frontend work during sim-to-production conversion, **always load the `impeccable` skill first**. The user expects production-grade visual quality, not generic AI aesthetics. Key principles:

- Remove all demo-era visual effects (MatrixRain, scanlines, glow borders, animated pulses on decorative elements)
- Use the `impeccable` skill's design guidelines for typography, color, spacing, and layout
- Follow the "AI Slop Test": if someone would immediately recognize this as AI-generated, redesign it
- Load `impeccable` via `skill_view(name='impeccable')` before writing any frontend code
- When the user says "use elite design skills" or "make it sleek and immaculate", this is an explicit signal to load `impeccable` and follow its patterns rigorously

After each phase:
- [ ] `bun run build` passes with no TS errors (filter: `npx tsc --noEmit 2>&1 | grep '^src/'`)
- [ ] New feature works (wallet connects, API returns data, etc.)
- [ ] Simulation fallback still functions
- [ ] No console errors in browser — specifically check for hydration mismatch (`Hydration failed because the server rendered HTML didn't match the client`)
- [ ] Store state updates correctly
- [ ] Capital shows null/"Connect Wallet" when no wallet connected (not stale DB values)
- [ ] Dead imports removed (grep for replaced hooks: `grep -rn 'useWebSocket\\|useSimulation' src/`)
- [ ] RainbowKit modal fires on click (not just button renders) — verify in browser

## E2E Audit Checklist

After conversion, run this checklist before declaring "done":

1. **First Load**: Onboarding modal appears as fullscreen overlay (not inline below dashboard). Modal blocks dashboard until dismissed. Dismissal persists to localStorage.

2. **Wallet Connection**: Connect button in header → RainbowKit modal → auto-switch network → balances appear. Capital shows wallet balance, not stale DB value.

3. **Market Data**: Live API data, not hardcoded arrays. Each market shows title, YES/NO prices, volume, category. No `mulberry32`, `seededRandom`, `Math.exp()` for business data.

4. **Trade Execution**: "Trade" button on each market → modal with YES/NO selector → amount input → executes (check allowance → approve → place order) → tx hash shown → trade recorded in DB.

5. **AI Analysis**: "Analyze" button works WITHOUT wallets. Fetches live markets → sends to LLM → results in Agent Console.

6. **Performance**: Real data from trade history, not fake curves. No hardcoded milestones. Empty state when no trades.

7. **Empty States**: Every component handles "no data" gracefully. No broken charts. Helpful messages.

8. **API Audit**: All `/api/*` routes return real data. No `Math.random()` for business data. Timeouts set appropriately.

### Key Patterns to Check

- **Fake data in API routes**: Search for `Math.exp()`, `Math.sin()`, `Math.random()` in route files. Replace with DB queries.
- **Onboarding below dashboard**: Must be `fixed inset-0 z-50` fullscreen overlay, not inline component.
- **Missing trade buttons**: Every market row needs a "Trade" button that opens a modal.
- **Analyze requires wallets**: Should fetch markets directly, not wallets first.
- **Stale seed data in DB**: Clear all seed data before production. Check `AgentState`, `Wallet`, `Trade`, `NewsEvent` tables.

### Verification Commands

```bash
curl -s localhost:3000/api/health
curl -s localhost:3000/api/markets | head -c 100
curl -s localhost:3000/api/agent | head -c 100
curl -s localhost:3000/api/performance | head -c 100
grep -rn "mulberry32\|seededRandom\|Math.exp.*growth\|startCapital.*25\|endCapital.*4237" src/
grep -rn "useSimulation\|useWebSocket\|MatrixRain" src/
npm run build 2>&1 | grep -E "✓|✗|Failed"
```

## Reference Files

- `references/wagmi-v2-polygon-setup.md` — wagmi v2 config for Polygon mainnet
- `references/zustand-store-update-pattern.md` — Zustand store update pattern
- `references/polymarket-api-integration.md` — Polymarket API quirks, DNS bypass, edge scoring
- `references/replacing-simulation-with-polling.md` — Replacing dead WebSocket/simulation hooks with React Query polling
- `references/production-build-patterns.md` — Next.js 16 + Turbopack + Bun build config
- `references/real-performance-from-trades.md` — Real performance time series from trade history
