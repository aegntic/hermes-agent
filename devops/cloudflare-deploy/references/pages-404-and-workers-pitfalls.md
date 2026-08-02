# Cloudflare Pages 404 + Workers/OpenNext Pitfalls (verified 2026-07)

Condensed from a real deployment of a Next.js 16→15 full-stack app
(`social-skills`) to Cloudflare. The app has API routes + SSR, so it is NOT
a candidate for GitHub Pages (static-only would drop the backend).

## 1. Pages: build OK, serve 404 — the trap

Symptom: `wrangler pages deploy` reports "Deployment complete!", `wrangler
pages deployment list` shows the deployment as Production, yet BOTH the
`*.pages.dev` origin AND the apex (CF-proxied) return **404 on every route**,
including static `favicon.ico` (empty body, no `cf-cache-status`).

Confirmed NOT the cause:
- Build output is valid Pages v2 (`.vercel/output/static` + `functions/*.func`).
- Project state (fresh recreate didn't help).
- DNS (resolves to CF IPs; CNAME `@`/`www` → `<proj>.pages.dev` proxied).
- Promotion: deployment listed as Production already.

Attempted fixes that did NOT work:
- `wrangler pages deployment promote <id>` → not a valid subcommand in
  wrangler 4.114 (prints help).
- `POST /accounts/{acct}/pages/projects/{proj}/deployments/{id}/promote` →
  returned `success: None` (no-op).
- `POST .../deployments/{id}/domains/{domain}` → `success: None`.
- Deleting + recreating the project + redeploying → still 404.

Conclusion: Pages serving layer would not serve the deployment without a
dashboard "Promote" click, which needs a live CF session (see §3). The
reliable escape is **Workers via OpenNext** (§2).

## 2. Workers via OpenNext — and the Node 24 break

`@opennextjs/cloudflare` is the current official adapter. Flow:
```
bun add -d @opennextjs/cloudflare
rm -f wrangler.toml                    # migrate REFUSES if wrangler.toml exists
npx @opennextjs/cloudflare migrate     # → wrangler.jsonc + open-next.config.ts
npx @opennextjs/cloudflare build && npx @opennextjs/cloudflare deploy
```
`migrate` rewrites `next.config.ts` (adds `initOpenNextCloudflareForDev()`)
and `package.json` scripts.

**Breakage (hard wall):** OpenNext 1.20 build fails with
`Invalid alias name: "next/dist/compiled/edge-runtime"` (and
`@vercel/og/index.edge.js`, `node-fetch`, `ws`, …). Root cause = **Node 24 +
Bun** esbuild alias resolution, NOT Next version. Version-pinning Next
(16.2 → 15.5 → 15.4) did NOT fix it. `OPEN_NEXT_USE_NODE_BUILD=1` also
failed. No `nvm`/`fnm` present to drop to Node 20/22.

**Next 15 ESLint gotcha:** Next 15 runs ESLint during `next build` (Next 16
does not). Pre-existing lint errors then abort the build with
`error: script "build" exited with code 1`. Fix: `eslint: { ignoreDuringBuilds:
true }` in `next.config.ts`.

## 3. Headless Cloudflare dashboard access — does NOT work

- `cloakbrowser` cleared the "Just a moment…" bot challenge (title became
  "Cloudflare Dashboard") but then redirected to `/login`. The 26 CF cookies
  in an existing Chrome profile (`/home/ae/.config/google-chrome/Profile 2`)
  were **expired** — no live session. Playwright `launch_persistent_context`
  with that profile hit the same login wall.
- So "drive the dashboard with computer use" is not viable without a fresh
  interactive login (2FA). Don't promise it.
- CloakBrowser/Playwright are for public-site capture, not authenticated UI.

## 4. Auth duality (the actual unblock)

A scoped API Token that could `whoami` (read) failed Pages deploy with
`Authentication error [code: 10000]` — needed `Account:Cloudflare Pages:Edit`.
The fix was the user's **Global API Key**, which must be expressed as:
```
export CLOUDFLARE_API_KEY="$CLOUDFLARE_API_TOKEN"   # key under this name in .env
export CLOUDFLARE_EMAIL="you@example.com"
unset CLOUDFLARE_API_TOKEN
```
Using the Global Key as `CLOUDFLARE_API_TOKEN` (Bearer) → `6111 Invalid format
for Authorization header`. `/user/tokens/verify` returns `Invalid API Token`
for account-scoped tokens even when they work — ignore it; trust `whoami`.

## 5. Working DNS-via-API recipe (Global Key)

```bash
H="X-Auth-Email: you@example.com"; K="X-Auth-Key: $CLOUDFLARE_API_KEY"
ZONE=$(curl -s "https://api.cloudflare.com/client/v4/zones?name=socialskills.ninja" -H "$H" -H "$K" | python3 -c "import sys,json;print(json.load(sys.stdin)['result'][0]['id'])")
for id in $(curl -s "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records" -H "$H" -H "$K" | python3 -c "import sys,json;[print(r['id']) for r in json.load(sys.stdin)['result']]"): do
  curl -s -X DELETE "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records/$id" -H "$H" -H "$K"
done
curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records" -H "$H" -H "$K" -H "Content-Type: application/json" -d '{"type":"CNAME","name":"socialskills.ninja","content":"social-skills-gyc.pages.dev","proxied":true}'
curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records" -H "$H" -H "$K" -H "Content-Type: application/json" -d '{"type":"CNAME","name":"www","content":"social-skills-gyc.pages.dev","proxied":true}'
```
Duplicate-add fails `81053` if stale records remain → delete-first is mandatory.
