# wagmi v2 + RainbowKit + Polygon Setup

## Two Config Patterns

### Pattern A: With WalletConnect project ID (recommended — mobile + QR support)

```typescript
// wagmi-config.ts
import { getDefaultConfig } from '@rainbow-me/rainbowkit'
import { polygon } from 'wagmi/chains'

export const config = getDefaultConfig({
  appName: 'Your App',
  projectId: process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID!,
  chains: [polygon],
  ssr: true,
})
```

Requires env var: `NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID`
Get free ID at: https://dashboard.reown.com (WalletConnect rebranded to Reown)

### Pattern B: Injected wallets only (no mobile/QR)

```typescript
// wagmi-config.ts
import { http, createConfig } from 'wagmi'
import { polygon } from 'wagmi/chains'

export const config = createConfig({
  chains: [polygon],
  transports: {
    [polygon.id]: http(),
  },
})
```

### Provider Nesting (Next.js app) — same for both patterns

```
WagmiProvider (config)
  └─ QueryClientProvider (queryClient)
       └─ RainbowKitProvider
            └─ app children
```

```typescript
// Providers.tsx
'use client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useState } from 'react'
import { WagmiProvider } from 'wagmi'
import { RainbowKitProvider } from '@rainbow-me/rainbowkit'
import { config } from '@/lib/wagmi-config'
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

### Critical Gotchas

1. **No JSX in config files** — Keep wagmi-config.ts pure TypeScript, no React components.
2. **RainbowKit styles import** — must be in a client component:
   ```typescript
   import '@rainbow-me/rainbowkit/styles.css'
   ```
3. **Polygon USDC Contract Address**: `0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174`
4. **SSR mode** — Use `ssr: true` in getDefaultConfig for Next.js apps to avoid hydration mismatches.
5. **queryClient via useState** — Create QueryClient inside useState to avoid re-creation on every render in dev mode.

### Prisma + Next.js Env Gotcha

Prisma CLI does NOT read `.env.local`. Only reads `.env`.
Fix: `ln -sf .env.local .env` in project root before `prisma db push` or `prisma migrate`.

### Build Verification

```bash
npx tsc --noEmit --pretty 2>&1 | grep '^src/'  # errors in your code only
bun run build 2>&1 | tail -20
```

node_modules type errors (viem, ox, wagmi) are normal and can be ignored — they don't affect the build.
