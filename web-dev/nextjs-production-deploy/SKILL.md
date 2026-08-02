---
name: nextjs-production-deploy
description: Production deployment patterns for Next.js apps — build configuration, standalone output pitfalls, mock data cleanup, wallet connection debugging, and environment variable handling. Use when deploying Next.js to production, debugging build/start failures, cleaning stale seed data, or troubleshooting wallet connections.
---

# Next.js Production Deployment

## Build Configuration

### Standalone Output + Turbopack

Next.js 16 with Turbopack does **not** produce a standalone `server.js`. The `output: "standalone"` config + post-build `cp` commands silently fail.

**Do NOT use:**
```json
// package.json
"build": "next build && cp -r .next/static .next/standalone/.next/ && cp -r public .next/standalone/"
```
```ts
// next.config.ts
output: "standalone"  // Doesn't work with Turbopack
```

**Do use:**
```ts
// next.config.ts — remove output: "standalone" entirely
const nextConfig: NextConfig = {
  typescript: { ignoreBuildErrors: true },
  reactStrictMode: false,
};
```
```json
// package.json
"build": "next build",
"start": "NODE_ENV=production next start -p 3000"
```

### Type Errors

Next.js 16 beta + `bun-types` produces ~30 pre-existing type errors in `node_modules/`. These are harmless if `ignoreBuildErrors: true` is set. Do NOT try to fix them.

## Mock Data Cleanup

### The Problem

Deleting `prisma/seed.ts` does **not** remove data already seeded into the database. Stale seed data persists in `dev.db` and serves as "real" data to API routes.

### Detection

Check API responses for suspiciously perfect data:
- Round numbers (e.g., `currentCapital: 4237`, `totalPnl: 4212`)
- Exactly 15 wallets, 12 markets, 55 trades, etc.
- `winRate: 0.787`, `sharpeRatio: 3.24` — too clean

### Fix

```bash
# Clear all tables via Prisma
npx tsx -e "
const { PrismaClient } = require('@prisma/client');
const db = new PrismaClient();
async function main() {
  await db.agentDecision.deleteMany();
  await db.trade.deleteMany();
  await db.newsEvent.deleteMany();
  await db.market.deleteMany();
  await db.wallet.deleteMany();
  await db.agentState.deleteMany();
  await db.connectedWallet.deleteMany();
  console.log('Database cleared');
}
main().finally(() => db.\$disconnect());
"
```

### Prevention

- Always check API routes for hardcoded mock generators (`Math.exp()`, `Math.sin()`, `mulberry32`, `seededRandom`)
- Search the entire `src/` directory: `grep -r "mulberry32\|seededRandom\|Math.exp.*growth" src/`
- Check `prisma/seed.ts` exists — if it was deleted, the DB likely still has its data

## Wallet Connection (RainbowKit + wagmi)

### Configuration

```ts
// src/lib/wagmi-config.ts
import { http } from 'wagmi'
import { polygon, mainnet } from 'wagmi/chains'
import { getDefaultConfig } from '@rainbow-me/rainbowkit'

const projectId = process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID || 'YOUR_PROJECT_ID'

export const config = getDefaultConfig({
  appName: 'Your App',
  projectId,
  chains: [polygon, mainnet],
  transports: {
    [polygon.id]: http('https://polygon-bor-rpc.publicnode.com'),
    [mainnet.id]: http('https://eth.llamarpc.com'),
  },
  ssr: true,
})
```

### WalletConnect Project ID Validation

An invalid project ID fails silently — RainbowKit shows a connect button but nothing happens when clicked.

**Verify the project ID:**
```bash
curl -s "https://explorer-api.walletconnect.com/v3/projects/YOUR_PROJECT_ID"
# If returns {"error":"Not Found"} → ID is invalid
```

**Fix:** Create a project at https://dashboard.reown.com (formerly cloud.walletconnect.com) and update `NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID` in `.env.local`.

**Fallback for local development:**
```ts
// src/lib/wagmi-config.ts
const projectId = process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID || 'b56e18d47c72ab683b10814fe9495694'
if (!process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID) {
  console.warn('[wagmi-config] NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID not set — using localhost testing ID. Create a project at https://dashboard.reown.com for production.')
}
```
The fallback ID `b56e18d47c72ab683b10814fe9495694` is Reown's public localhost testing ID — works for local dev, not for production.

### MetaMask vs Rainbow Wallet

- **MetaMask browser extension**: Works without WalletConnect project ID (uses `window.ethereum` directly)
- **Rainbow Wallet mobile**: Requires valid WalletConnect project ID
- Both are supported by `getDefaultConfig` from RainbowKit

### Multi-Wallet Extension Conflicts

**Symptom:** `Uncaught TypeError: Cannot redefine property: ethereum` in browser console. Happens when multiple wallet extensions (MetaMask, Rainbow, Coinbase Wallet, etc.) all inject `window.ethereum` and try to overwrite each other.

**Do NOT dismiss this as "just a browser extension issue."** Users often have 2+ wallet extensions installed. Handle it proactively:

#### 1. Ethereum Proxy Script (inject in `<head>`)

Add to `src/app/layout.tsx` before any other scripts:

```tsx
// In <head> of layout.tsx
<script
  type="text/javascript"
  dangerouslySetInnerHTML={{
    __html: `(function(){var a=[],b=window.ethereum;if(b&&a.push(b),Object.defineProperty(window,"ethereum",{configurable:!0,enumerable:!0,get:function(){return a.length>0?a[0]:b||void 0},set:function(c){c&&"object"==typeof c&&!a.includes(c)&&a.push(c),b||(b=c)}}),b)window.dispatchEvent(new Event("ethereum#initialized"))})();`,
  }}
/>
```

This proxy:
- Collects all `window.ethereum` providers into an array as extensions inject them
- Returns the first provider as primary (usually MetaMask)
- Prevents extensions from overwriting each other
- Dispatches `ethereum#initialized` event for wagmi/RainbowKit detection

#### 2. Error Boundary (catch failures gracefully)

Create `src/components/WalletErrorBoundary.tsx`:

```tsx
'use client'
import { Component, ReactNode } from 'react'

interface Props { children: ReactNode }
interface State { hasError: boolean; error: Error | null }

export class WalletErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error: Error): State {
    if (error.message?.includes('ethereum') || error.message?.includes('Cannot redefine')) {
      return { hasError: true, error }
    }
    throw error
  }

  handleRetry = () => this.setState({ hasError: false, error: null })

  render() {
    if (this.state.hasError) {
      return (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/90 p-4">
          <div className="max-w-md rounded-2xl border border-amber-500/30 bg-gray-900 p-6 text-center">
            <h2 className="mb-2 text-lg font-bold text-white">Wallet Conflict Detected</h2>
            <p className="mb-4 text-sm text-gray-400">
              Multiple wallet extensions are conflicting. Disable all but one wallet extension, then refresh.
            </p>
            <button onClick={this.handleRetry} className="rounded-lg bg-green-500/20 px-6 py-2 text-sm font-bold text-green-400 hover:bg-green-500/30">
              Retry
            </button>
          </div>
        </div>
      )
    }
    return this.props.children
  }
}
```

Wrap the app in `layout.tsx`:
```tsx
<WalletErrorBoundary>
  <Providers>
    {children}
    <Toaster />
  </Providers>
</WalletErrorBoundary>
```

#### 3. User Communication

If users report wallet issues, the professional response is:
1. Acknowledge the conflict is common and fixable
2. Explain they should use one wallet extension at a time
3. Provide the error boundary as a safety net
4. Never say "this is a browser extension issue, not our problem"

See `references/multi-wallet-ethereum-proxy.md` for the full proxy script and error boundary implementation.

### Common Issues

1. **Port already in use**: `lsof -ti:3000 | xargs kill -9` then restart
2. **SSR hydration mismatch**: Ensure `ssr: true` in wagmi config
3. **Wrong chain**: RainbowKit auto-switches, but verify `chainId` in `useAccount()`
4. **Multiple next-server processes**: Kill ALL `next-server` PIDs, not just the first one. Check with `ss -tlnp | grep 3000`
5. **Multi-wallet conflicts**: See "Multi-Wallet Extension Conflicts" section above
### Multi-wallet conflicts**: See "Multi-Wallet Extension Conflicts" section above
6. **App Router global CSS parse failure** (`Module parse failed: Unexpected character '@' (1:0)` or `Unknown word //`): See "App Router Global CSS Pipeline (Next 15 + Tailwind v4)" section below. Full reproduction recipe + working workaround: `references/app-router-css-pipeline.md`.

## App Router Global CSS Pipeline (Next 15 + Tailwind v4)

**Symptom:** With Next.js 15 + Tailwind v4 (`@import "tailwindcss"`, `@theme inline` in `src/app/globals.css`), dev server returns 500 on every route. Error message:

```
Module parse failed: Unexpected character '@' (1:0)
> @import "tailwindcss";
| /* ─── Design Tokens ───
```

Or after partial fixes, the same chain shows `Unknown word //` at line 1 with output like:
```
1 | // Imports
2 | import ___CSS_LOADER_API_IMPORT___ from "..../css-loader/src/runtime/api.js";
3 | var ___CSS_LOADER_EXPORT___ = ___CSS_LOADER_API_IMPORT___(true);
```

**Root cause:** Next.js 15's RSC layer (`app/globals.css` imported from `app/layout.tsx`) runs through only `next-flight-css-loader` in the default chain. It returns a hash placeholder for HMR, but webpack's JS parser sees the raw CSS bytes first and crashes on `@` or `:` characters. Tailwind v4's PostCSS plugin's output (`@layer`/`@property` declarations) breaks the chain.

**Diagnose:** Add a dump rule in `next.config.js` to inspect what the chain actually contains:
```js
webpack: (config) => {
  config.module.rules.forEach((rule, i) => {
    if (!rule.oneOf) return;
    rule.oneOf.forEach((sub, j) => {
      const testStr = sub.test && sub.test.toString();
      if (!testStr || !testStr.includes("css")) return;
      const uses = Array.isArray(sub.use) ? sub.use.map((u, k) => {
        if (typeof u === "object" && u.loader) {
          const ll = typeof u.loader === "string" ? u.loader.split("/").pop() : "<fn>";
          return `use[${k}]=${ll}`;
        }
        return `use[${k}]=${typeof u}`;
      }).join(" ") : `use=${typeof sub.use}`;
      console.log(`R[${i}][${j}] test=${testStr.substring(0, 50)} ${uses}`);
    });
  });
  return config;
}
```

You'll see that the App Router global CSS rule in Next 15 only has `next-flight-css-loader` — no `css-loader`/`postcss-loader`.

**Working fix (workaround):** Pre-process `src/app/globals.css` via Tailwind v4 PostCSS at build time, then import the flat output. Plus a webpack hook to force `src/app/**/*.css` through `css-loader` + `postcss-loader`:

```js
// next.config.js
const path = require("path");
const cssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/css-loader/src");
const postcssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/postcss-loader/src");

module.exports = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack: (config) => {
    // ponytail: prepend a rule that forces every CSS file under src/app/ through
    // css-loader + postcss-loader with @tailwindcss/postcss so webpack treats
    // them as CSS modules instead of crashing on raw @-tokens.
    config.module.rules.unshift({
      test: /\.css$/,
      include: [path.resolve("./src/app")],
      use: [
        {
          loader: cssLoader,
          options: {
            importLoaders: 1,
            modules: false,
            url: false,
            postcss: () => ({
              postcss: require("postcss"),
              postcssWithPlugins: require("postcss")([require("@tailwindcss/postcss")()]),
            }),
          },
        },
        {
          loader: postcssLoader,
          options: {
            postcss: () => ({
              postcss: require("postcss"),
              postcssWithPlugins: require("postcss")([require("@tailwindcss/postcss")()]),
            }),
          },
        },
      ],
    });
    return config;
  },
};
```

**Loader order is the most-counterintuitive part:** `use: [cssLoader, postcssLoader]` reads left-to-right in source, but webpack 5 runs them **right-to-left**. So `postcssLoader` runs first on raw CSS, then `cssLoader` consumes PostCSS's output and converts to a JS module. If you reverse the array to `[postcssLoader, cssLoader]`, the order flips — `cssLoader` runs first, produces `// Imports` JS preamble, then `postcssLoader` chokes on JS comment syntax.

**`options.postcss` factory is required on BOTH loaders** (not just `postcssLoader`):
- Next's `css-loader` calls `rawOptions.postcss()` internally to compute the `importLoaders` chain
- `postcss-loader` calls it to get the postcss instance with plugins
- A bare function `() => ({ postcss, postcssWithPlugins })` works for both

**Why not fix Next.js itself?** Two viable paths: (a) downgrade to Next 14 (last version with the legacy Pages-Dir + App-Router overlap that worked), or (b) pin Tailwind to v3 (v3's `@tailwindcss/postcss` no longer exists; the legacy `tailwindcss` PostCSS plugin is pre-Tailwind v4 and works on Next 15's chain). Both are heavy migrations. The above workaround is minimal.

**Verification:**
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/whyareyoulikethis
# Expected: 200
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000/
# Other pages may still 500 if they use Tailwind utility classes — strip Tailwind
# from globals.css if you only need custom CSS (e.g., a doomscroll hero page).
```

## Environment Variables

- `NEXT_PUBLIC_*` vars are baked in at build time — must be set before `npm run build`
- Non-public vars (e.g., `XAI_API_KEY`, `DATABASE_URL`) are read at runtime
- `.env.local` overrides `.env` — check both files for conflicts
- Restart the Next process after any `.env.local` change; running servers keep old env

### Stripe + public BASE_URL (checkout apps)

```bash
# Shape-only audit — never print full secrets
python3 - <<'PY'
from pathlib import Path
p = Path('.env.local')
if not p.exists():
    print('MISSING .env.local'); raise SystemExit(1)
for line in p.read_text().splitlines():
    if '=' not in line or line.strip().startswith('#'): continue
    k,v = line.split('=',1); v=v.strip().strip('"').strip("'")
    if k.startswith(('STRIPE','NEXT_PUBLIC_STRIPE')) or k in ('NEXT_PUBLIC_BASE_URL','ADMIN_PASS','COMFY_ENDPOINT'):
        bad = (not v or len(v)<12 or '...' in v or 'placeholder' in v.lower()
               or (k=='NEXT_PUBLIC_BASE_URL' and ('localhost' in v or not v.startswith('https://'))))
        print(f"{k}: {'NEEDS_REAL' if bad else 'ok'} len={len(v)}")
PY
```

- Checkout success/cancel URLs come from `NEXT_PUBLIC_BASE_URL` — localhost breaks live Stripe return + webhook signing.
- Pilot: `stripe listen --forward-to http://localhost:3000/api/stripe/webhook` → paste `whsec_…`.
- Live: webhook on the **same** public HTTPS host as `NEXT_PUBLIC_BASE_URL` for `checkout.session.completed`.
- Rotate bootstrap admin passwords in config before real traffic.

## Hosting choice: FS-backed / GPU apps vs pure serverless

**Scan first** (before Vercel or CF Pages):

```bash
rg -n "fs\\.(read|write|append|mkdir|copy)|process\\.cwd\\(\\)|data/jobs|/uploads" app lib --glob '!node_modules'
```

| Path | When |
|------|------|
| **Local Next + tunnel** | Fastest income — keep FS + GPU on the machine |
| **Named CF Tunnel → sticky hostname** | Same runtime, stable DNS under a CF zone you own |
| **Vercel / CF Pages alone** | **No** until durable store (R2/S3 + DB) + async worker rewrite |

```bash
# Ephemeral
cloudflared tunnel --url http://localhost:3000
# Sticky
cloudflared tunnel create APP_NAME
cloudflared tunnel route dns APP_NAME subdomain.yourzone.com
cloudflared tunnel run APP_NAME
```

### Credential inventory (names only)

```bash
vercel whoami 2>&1 | head -5
wrangler whoami 2>&1 | head -25
wrangler pages project list 2>&1 | head -40
# never cat full .env into chat; shape-audit STRIPE/BASE_URL only
```

**Vercel red flags:** FS queue under `data/*` dies between invocations; `localhost` COMFY is unreachable; long GPU polls blow serverless timeouts.

Full pattern: `references/fs-backed-income-golive.md`

## Next.js 16 + Bun + Turbopack Deployment (Session 2026-05-10)

Tested deployment of polymarket-auto with Bun 1.3.11, Next.js 16.1.3, Turbopack.

### Install Quirk
Bun may report "no changes" and skip install when `node_modules` doesn't exist (stale cache). Fix:
```bash
rm -rf node_modules .next && bun install --no-cache
```

### Type Errors
`bun-types` produces ~30 pre-existing type errors in `node_modules/`. These are harmless — ensure `ignoreBuildErrors: true` is set in `next.config.ts`.

### Build + Start
```bash
bun install
npx prisma generate
npx next build
NODE_ENV=production npx next start -p 3000 &
```

### Verify
```bash
sleep 3 && curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/api/health
# Expected: 200
```

See `references/deployment-nextjs-bun-turbopack.md` for full session-tested commands and environment details.

## Prerender Errors

### Symptom: `Error occurred prerendering page "/"` with `ReferenceError: X is not defined`

This means a component or import used in the page is not properly imported. Common cause: a patch accidentally removed an import.

**Fix:**
1. Check the error message for the exact undefined name (e.g., `ToastNotificationSystem is not defined`)
2. Re-read the file's import section: `read_file(path='src/app/page.tsx', limit=30)`
3. Add back the missing import
4. Rebuild: `npm run build`

**Prevention:** After every patch to imports, re-read the import section to verify nothing was lost.

### Symptom: CSS/JS chunks return 500 or 404 in browser

The browser is caching old chunk references from a previous build. The new build has different file hashes.

**Fix:** Hard refresh the browser (Ctrl+Shift+R or Cmd+Shift+R). If that doesn't work, clear the browser cache.

**Verify server is serving correct files:**
```bash
# Check the HTML references
curl -s http://localhost:3000 | grep -oE 'href="/_next/static/chunks/[^"]*\.css"'

# Verify those files return 200
curl -s -o /dev/null -w "%{http_code}" "http://localhost:3000/_next/static/chunks/HASH.css"
**Prevention:** After every patch to imports, re-read the import section to verify nothing was lost. Build immediately after import changes to catch missing imports early.

### Symptom: CSS/JS chunks return 500 or 404 in browser after rebuild

The browser is caching old chunk references from a previous build. The new build has different file hashes.

**Fix:** Hard refresh the browser (Ctrl+Shift+R or Cmd+Shift+R). If that doesn't work, clear the browser cache entirely.

**Verify server is serving correct files:**
```bash
# Check what chunks the HTML references
curl -s http://localhost:3000 | grep -oE 'href="/_next/static/chunks/[^"]*\.css"'

# Verify those files return 200
for f in $(curl -s http://localhost:3000 | grep -oE '(href|src)="/_next/static/chunks/[^"]*"' | grep -oP '(?<=")[^"]*' | sort -u | head -10); do
  echo -n "$f: "; curl -s -o /dev/null -w "%{http_code}" "http://localhost:3000$f"; echo
done
```

```bash
# 1. Build succeeds
npm run build

# 2. Server starts
npm start &
sleep 3

# 3. Health endpoint responds
curl -s http://localhost:3000/api/health | python3 -m json.tool

# 4. No fake data in API responses
curl -s http://localhost:3000/api/agent | python3 -m json.tool
# Check: currentCapital should be capitalBase (not some inflated number)

# 5. Performance endpoint returns real data
curl -s http://localhost:3000/api/performance | python3 -m json.tool
# Check: series should have real timestamps, not 8-hour-old fake data

# 6. All CSS/JS chunks return 200
for f in $(curl -s http://localhost:3000 | grep -oE '(href|src)="/_next/static/chunks/[^"]*"' | grep -oP '(?<=")[^"]*' | sort -u | head -10); do
  echo -n "$f: "; curl -s -o /dev/null -w "%{http_code}" "http://localhost:3000$f"; echo
done
```
