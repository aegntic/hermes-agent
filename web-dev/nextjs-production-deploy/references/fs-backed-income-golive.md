# FS-backed Next.js income GO_LIVE

Use when shipping a Next.js app that mixes **Stripe checkout**, **local disk job state**, and optional **local GPU** (ComfyUI, etc.).

## Decision tree

```
App writes to data/* (jobs.json, uploads, results) OR long-polls local GPU?
├─ YES → tunnel the host (cloudflared/ngrok) or named CF Tunnel
│        Do NOT put paid checkout origin on Vercel/Pages alone
└─ NO (stateless API + external DB/R2) → Pages/Workers/Vercel are fine
```

## Credential inventory (safe)

| Check | Command |
|-------|---------|
| Vercel auth | `vercel whoami` — empty `~/.local/share/com.vercel.cli/auth.json` (`{}`) means not logged in |
| CF / Wrangler | `wrangler whoami` + `wrangler pages project list` |
| Domain match | grep project table for brand names (`threshold`, `muse`) — absence means buy/reuse subdomain |
| Stripe keys shape | parse `.env.local` for len / `...` / `placeholder` / `localhost` BASE_URL — never print secrets |
| Tunnel tools | `cloudflared --version`, `ngrok version`, `stripe --version` |

## Must-set env

```bash
NEXT_PUBLIC_BASE_URL=https://PUBLIC_HOST   # not localhost once taking money
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_… or pk_live_…
STRIPE_SECRET_KEY=sk_test_… or sk_live_…
STRIPE_WEBHOOK_SECRET=whsec_…             # for THIS host
COMFY_ENDPOINT=http://127.0.0.1:8188      # local GPU; must not be localhost if Node is remote
ADMIN_PASS=rotated-secret
```

Restart Next after env edits.

## Stripe

```bash
stripe login
# pilot (local + tunnel still hits localhost origin internally):
stripe listen --forward-to http://localhost:3000/api/stripe/webhook
# live:
stripe webhooks create \
  --url "https://PUBLIC_HOST/api/stripe/webhook" \
  --events checkout.session.completed
# test card (test mode): 4242 4242 4242 4242
```

`NEXT_PUBLIC_BASE_URL` feeds Checkout `success_url` / `cancel_url`.

## Paths ranked for cash

1. **Ephemeral tunnel**
   ```bash
   docker compose up -d   # if GPU is compose
   npm run build && npm run start
   cloudflared tunnel --url http://localhost:3000
   ```
2. **Named CF Tunnel** under an owned CF zone (e.g. `muse.example.com`)
   ```bash
   cloudflared tunnel create APP
   cloudflared tunnel route dns APP subdomain.zone.com
   cloudflared tunnel run APP
   ```
3. **Vercel / Pages** only after storage rewrite (R2/S3 + DB) and async job worker; public `COMFY_ENDPOINT`.

## Smoke checklist

```bash
curl -s -o /dev/null -w '%{http_code}\n' "$NEXT_PUBLIC_BASE_URL"
curl -sf http://127.0.0.1:8188/ && echo COMFY_OK
# browser: checkout → webhook → job paid/processing/completed → gallery
# mission/allocation log appends if product has it
```

## Pitfalls

- Treating "Vercel is installed" as deploy-ready when auth is empty.
- Listing marketing CF Pages domains as proof of product domain (`threshold.*` may not exist).
- Default admin passwords left in `config.ts` fallbacks after go-live.
- `pk_test_` / `sk_test_` / living webhook secrets mismatched (mode vs host).
- Long work inside Stripe webhook on serverless — use queue + worker on FS/GPU host.

## Example project note (Threshold Muse Studio)

- Repo-local checklist lived at `docs/GO_LIVE.md`.
- CF account had many Pages sites (`aegntic.ai`, etc.) but no `muse`/`threshold` product domain.
- Vercel CLI present without credentials (`auth.json` = `{}`).
- Pattern: FS `data/jobs.json` + Comfy on `:8188` → tunnel-first go-live.
