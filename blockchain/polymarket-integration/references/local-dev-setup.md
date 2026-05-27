# Polymarket Integration — Local Dev Setup (Session 2026-05-02)

Tested steps to get `polymarket-auto` (Next.js + Prisma + wagmi) running locally.

## Prerequisites
- Bun runtime installed
- xAI API key (for agent-decide endpoint)
- SQLite for local Prisma dev

## Step 1: Fix Package.json Dev Port
If `package.json` has hardcoded port (e.g., `"dev": "next dev -p 3456"`), remove the `-p` flag to use default 3000:
```json
"dev": "next dev"
```

## Step 2: Push Prisma Schema
Create local SQLite tables (fixes P2021 "table does not exist" errors):
```bash
cd ~/AE/01_Laboratory/polymarket-auto
DATABASE_URL="file:./dev.db" bunx prisma db push
```

## Step 3: Clear Port Conflicts
Kill any lingering processes on port 3000 (or your configured port):
```bash
lsof -ti :3000 | xargs -r kill -9
rm -f .next/dev/lock
```

## Step 4: Start Dev Server
Run manually from user terminal (Hermes tools cannot run long-lived servers):
```bash
cd ~/AE/01_Laboratory/polymarket-auto
DATABASE_URL="file:./dev.db" XAI_API_KEY=xai-<your-key> bun run dev
```

Wait for:
```
▲ Next.js 16.1.3 (Turbopack)
- Local:         http://localhost:3000
✓ Ready in ~320ms
```

## Step 5: Fix Common Client Errors
### Array Type Errors
If components throw `?.filter is not a function`, wrap API responses with array check:
```typescript
const edgeCount = useMemo(
  () => (Array.isArray(wallets) ? wallets.filter((w) => w.isEdgeTrader).length : 0),
  [wallets]
)
```

### Static File 404s
Add empty placeholder files to `public/` for missing assets:
```bash
touch public/index.css
```

## Verification
1. Open `http://localhost:3000`
2. Check browser console (F12) for errors
3. Test API routes:
   - `/api/markets` (should return 200 with mock/live data)
   - `/api/agent-decide` (POST with market data, should return Grok response)
4. Test wallet connection with 12-word seed phrase
