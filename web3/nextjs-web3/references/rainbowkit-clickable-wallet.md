# RainbowKit Clickable Wallet Pattern

## Problem
Metric cards or non-button UI showing "Connect Wallet" as static text — not clickable.

## Solution
Use `useConnectModal` from RainbowKit to open the wallet selection modal programmatically.

### Implementation

```typescript
'use client'

import { useConnectModal } from '@rainbow-me/rainbowkit'

export function DashboardPage() {
  const { openConnectModal } = useConnectModal()
  
  return (
    <div>
      {/* Static text → clickable button */}
      <button 
        onClick={() => openConnectModal()}
        className="text-sm font-bold text-[#64748b] hover:text-[#00ff41] transition-colors cursor-pointer bg-transparent border-none p-0"
      >
        Connect Wallet
      </button>
    </div>
  )
}
```

### In Metric Cards

```typescript
value={
  currentCapital !== null ? (
    <AnimatedCounter value={currentCapital} prefix="$" />
  ) : (
    <button onClick={() => openConnectModal()}>
      Connect Wallet
    </button>
  )
}
```

## Prerequisites
- RainbowKit installed: `bun add @rainbow-me/rainbowkit wagmi viem`
- `RainbowKitProvider` + `WagmiProvider` wrapping `layout.tsx` or `Providers.tsx`
- `useConnectModal` must be called inside RainbowKitProvider context
- **No hydration mismatch**: If the app reads localStorage in `useState(init)`, the SSR/client mismatch causes React to regenerate the DOM tree, breaking RainbowKit's modal context. The button renders but clicks do nothing. All localStorage-backed state must use the effect-sync pattern:
  ```typescript
  // Always init with defaults, not localStorage
  const [settings] = useState(DEFAULT_SETTINGS)
  useEffect(() => { const stored = readStorage(); if (stored) setSettings(stored) }, [])
  ```
  Check browser console for: `Hydration failed because the server rendered HTML didn't match the client`

## User Correction (2026-05-02)
"Connect Wallet" was static text — not wired to RainbowKit modal. User expects clickable UI elements to actually trigger wallet connection.
