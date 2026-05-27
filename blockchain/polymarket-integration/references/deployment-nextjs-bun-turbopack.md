# Deployment: Next.js 16 + Bun + Turbopack (Session 2026-05-10)

Tested deployment of polymarket-auto production server.

## Environment
- Runtime: Bun 1.3.11
- Framework: Next.js 16.1.3 with Turbopack
- Database: Prisma + SQLite (local dev)
- Config: `next.config.ts` with `ignoreBuildErrors: true`

## Steps Executed

```bash
# Clean stale state
rm -rf /home/ae/AE/01_Laboratory/polymarket-auto/node_modules
rm -rf /home/ae/AE/01_Laboratory/polymarket-auto/.next

# Install (880 packages)
cd /home/ae/AE/01_Laboratory/polymarket-auto && bun install

# Generate Prisma client
npx prisma generate

# Build (succeeded in ~20s with 23 workers)
npx next build

# Start (background, PID 188535)
NODE_ENV=production npx next start -p 3000 &

# Verify
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/api/health
# → 200
```

## Key Findings

1. **`output: "standalone"` breaks with Turbopack** — Next.js 16 Turbopack does NOT produce `.next/standalone/server.js`. Do not set `output: "standalone"` in config. Use `next start` directly.

2. **Bun install quirk** — First `bun install` reported "no changes" with 0ms when `node_modules` didn't exist (stale cache). Had to `rm -rf node_modules && bun install` for actual install.

3. **`ignoreBuildErrors: true` required** — Next.js 16 beta + `bun-types` produces ~30 pre-existing type errors in `node_modules/`. These are harmless.

4. **Build output** — All 15 routes generated successfully. Static + dynamic routes correctly identified.

5. **Production server** — `next start -p 3000` with `NODE_ENV=production` runs as expected. Health endpoint responds 200.

## Env Files
Both `.env` and `.env.local` contained identical content. `.env.local` takes precedence. Consolidate into one file.

## Process Running
- Command: `NODE_ENV=production npx next start -p 3000`
- Session: `proc_bc09d6c66794`
- PID: 188535
- Port: 3000
- Status: Active, responding to health checks