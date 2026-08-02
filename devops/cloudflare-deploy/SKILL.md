---
name: cloudflare-deploy
description: Deploy applications and infrastructure to Cloudflare using Workers, Pages, and related platform services. Use when the user asks to deploy, host, publish, or set up a project on Cloudflare.
---

# Cloudflare Deploy

Consolidated skill for building on the Cloudflare platform. Use decision trees below to find the right product, then load detailed references.

## Before Any Destructive DNS Change

Cloudflare DNS records are often the **only public path** to a backend. Tunnel
CNAMEs (`domain.com` → `<tunnel>.cfargotunnel.com`) commonly front a fly.io
app, an on-prem server, or a VM that has no other ingress. Deleting them
without first checking what depends on them severs that path and breaks the
site for as long as it takes to restore — which can be hours if the user
isn't at the keyboard. Before deleting **any** DNS record:

1. Inspect the dashboard view, not just the API. The dashboard shows tunnel
   records as `Type: Tunnel` (not `CNAME`) with the friendly tunnel name as
   `Content`; the API returns them as CNAMEs pointing at
   `<tunnel-uuid>.cfargotunnel.com`. If either representation is the only
   path, do not delete.
2. Trace the routing end-to-end. Read `~/.cloudflared/config.yml` for tunnel
   ingress targets; `fly.toml` for fly.io; `wrangler.toml` for Workers; the
   project's Vercel/Netlify domain settings for managed hosts. The record
   you're about to delete is load-bearing if it's the only thing connecting
   the public hostname to a backend.
3. If you must change routing, do the destination first and the source last
   (or do it in one transaction: add new record, verify it works, then
   delete the old one). Never "delete first, plan later" on production DNS.

This rule is the failure mode that breaks sites the fastest.

## Prerequisites

- When sandboxing blocks the deployment network calls, rerun with `sandbox_permissions=require_escalated`.
- The deployment might take a few minutes. Use appropriate timeout values.

## Authentication (Required Before Deploy)

Verify auth before `wrangler deploy`, `wrangler pages deploy`, or `npm run deploy`:

```bash
npx wrangler whoami    # Shows account if authenticated
```

Not authenticated? → `references/wrangler/auth.md`
- Interactive/local: `wrangler login` (one-time OAuth)
- CI/CD: token in `CLOUDFLARE_API_TOKEN` env var

### Two credential types — use the RIGHT env vars

| Credential | Env vars | Notes |
|------------|----------|-------|
| **API Token** (scoped) | `CLOUDFLARE_API_TOKEN` | Bearer-style; `wrangler` reads it directly. Needs correct scopes (see Token trap below). |
| **Global API Key** | `CLOUDFLARE_API_KEY` + `CLOUDFLARE_EMAIL` | NOT a token. Passing it as `CLOUDFLARE_API_TOKEN` fails with `6111 Invalid format for Authorization header`. Always split into the two vars. |

```bash
# Global API Key pattern (works when a scoped token is too narrow):
set -a && source .env && set +a
export CLOUDFLARE_API_KEY="$CLOUDFLARE_API_TOKEN"   # .env holds the key under this name
export CLOUDFLARE_EMAIL="you@example.com"
unset CLOUDFLARE_API_TOKEN
npx wrangler whoami    # → "logged in with an Global API Key"
```

> `wrangler` reads `CLOUDFLARE_API_TOKEN` from the SHELL env, not from a
> Next.js `.env`. Must `source .env` before `wrangler`/`curl` calls.
> User refuses to paste tokens in chat — use the file-drop pattern
> (gitignored `chmod 600` `.env`, then `source .env`).

## Quick Decision Trees

### "I need to run code"

```
Need to run code?
├─ Serverless functions at the edge → workers/
├─ Full-stack web app with Git deploys → pages/
├─ Stateful coordination/real-time → durable-objects/
├─ Long-running multi-step jobs → workflows/
├─ Run containers → containers/
├─ Multi-tenant (customers deploy code) → workers-for-platforms/
├─ Scheduled tasks (cron) → cron-triggers/
├─ Lightweight edge logic (modify HTTP) → snippets/
├─ Process Worker execution events (logs/observability) → tail-workers/
└─ Optimize latency to backend infrastructure → smart-placement/
```

### "I need to store data"

```
Need storage?
├─ Key-value (config, sessions, cache) → kv/
├─ Relational SQL → d1/ (SQLite) or hyperdrive/ (existing Postgres/MySQL)
├─ Object/file storage (S3-compatible) → r2/
├─ Message queue (async processing) → queues/
├─ Vector embeddings (AI/semantic search) → vectorize/
├─ Strongly-consistent per-entity state → durable-objects/ (DO storage)
├─ Secrets management → secrets-store/
├─ Streaming ETL to R2 → pipelines/
└─ Persistent cache (long-term retention) → cache-reserve/
```

### "I need AI/ML"

```
Need AI?
├─ Run inference (LLMs, embeddings, images) → workers-ai/
├─ Vector database for RAG/search → vectorize/
├─ Build stateful AI agents → agents-sdk/
├─ Gateway for any AI provider (caching, routing) → ai-gateway/
└─ AI-powered search widget → ai-search/
```

### "I need networking/connectivity"

```
Need networking?
├─ Expose local service to internet → tunnel/
├─ TCP/UDP proxy (non-HTTP) → spectrum/
├─ WebRTC TURN server → turn/
├─ Private network connectivity → network-interconnect/
├─ Optimize routing → argo-smart-routing/
├─ Optimize latency to backend (not user) → smart-placement/
└─ Real-time video/audio → realtimekit/ or realtime-sfu/
```

### "I need security"

```
Need security?
├─ Web Application Firewall → waf/
├─ DDoS protection → ddos/
├─ Bot detection/management → bot-management/
├─ API protection → api-shield/
├─ CAPTCHA alternative → turnstile/
└─ Credential leak detection → waf/ (managed ruleset)
```

### "I need media/content"

```
Need media?
├─ Image optimization/transformation → images/
├─ Video streaming/encoding → stream/
├─ Browser automation/screenshots → browser-rendering/
└─ Third-party script management → zaraz/
```

### "I need infrastructure-as-code"

```
Need IaC? → pulumi/ (Pulumi), terraform/ (Terraform), or api/ (REST API)
```

## Product Index

### Compute & Runtime
| Product | Reference |
|---------|-----------|
| Workers | `references/workers/` |
| Pages | `references/pages/` |
| Pages Functions | `references/pages-functions/` |
| Durable Objects | `references/durable-objects/` |
| Workflows | `references/workflows/` |
| Containers | `references/containers/` |
| Workers for Platforms | `references/workers-for-platforms/` |
| Cron Triggers | `references/cron-triggers/` |
| Tail Workers | `references/tail-workers/` |
| Snippets | `references/snippets/` |
| Smart Placement | `references/smart-placement/` |

### Storage & Data
| Product | Reference |
|---------|-----------|
| KV | `references/kv/` |
| D1 | `references/d1/` |
| R2 | `references/r2/` |
| Queues | `references/queues/` |
| Hyperdrive | `references/hyperdrive/` |
| DO Storage | `references/do-storage/` |
| Secrets Store | `references/secrets-store/` |
| Pipelines | `references/pipelines/` |
| R2 Data Catalog | `references/r2-data-catalog/` |
| R2 SQL | `references/r2-sql/` |

### AI & Machine Learning
| Product | Reference |
|---------|-----------|
| Workers AI | `references/workers-ai/` |
| Vectorize | `references/vectorize/` |
| Agents SDK | `references/agents-sdk/` |
| AI Gateway | `references/ai-gateway/` |
| AI Search | `references/ai-search/` |

### Networking & Connectivity
| Product | Reference |
|---------|-----------|
| Tunnel | `references/tunnel/` · **`references/cloudflared-tunnel-recipe.md`** (verified fallback when Pages+Workers fail) |
| Spectrum | `references/spectrum/` |
| TURN | `references/turn/` |
| Network Interconnect | `references/network-interconnect/` |
| Argo Smart Routing | `references/argo-smart-routing/` |
| Workers VPC | `references/workers-vpc/` |

### Security
| Product | Reference |
|---------|-----------|
| WAF | `references/waf/` |
| DDoS Protection | `references/ddos/` |
| Bot Management | `references/bot-management/` |
| API Shield | `references/api-shield/` |
| Turnstile | `references/turnstile/` |

### Media & Content
| Product | Reference |
|---------|-----------|
| Images | `references/images/` |
| Stream | `references/stream/` |
| Browser Rendering | `references/browser-rendering/` |
| Zaraz | `references/zaraz/` |

### Real-Time Communication
| Product | Reference |
|---------|-----------|
| RealtimeKit | `references/realtimekit/` |
| Realtime SFU | `references/realtime-sfu/` |

### Developer Tools
| Product | Reference |
|---------|-----------|
| Wrangler | `references/wrangler/` |
| Miniflare | `references/miniflare/` |
| C3 | `references/c3/` |
| Observability | `references/observability/` |
| Analytics Engine | `references/analytics-engine/` |
| Web Analytics | `references/web-analytics/` |
| Sandbox | `references/sandbox/` |
| Workerd | `references/workerd/` |
| Workers Playground | `references/workers-playground/` |

### Infrastructure as Code
| Product | Reference |
|---------|-----------|
| Pulumi | `references/pulumi/` |
| Terraform | `references/terraform/` |
| API | `references/api/` |

### Other Services
| Product | Reference |
|---------|-----------|
| Email Routing | `references/email-routing.md` |
| Email Workers | `references/email-workers.md` |
| Static Assets | `references/static-assets/` |
| Bindings | `references/bindings/` |
| Cache Reserve | `references/cache-reserve/` |
| **Pages 404 + Workers/OpenNext pitfalls** | `references/pages-404-and-workers-pitfalls.md` |

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/check_email_routing.py` | Quick audit of Email Routing config (settings, DNS, rules, addresses, catch-all) |

## Cloudflare MCP + Skills for Hermes (agent-setup)

Official bootstrap doc: `https://developers.cloudflare.com/agent-setup/prompt.md`
(verified 2026-07). Two outcomes: install CF **skills** + register **5 remote
MCP servers** (OAuth on first tool use).

**Remote MCP servers to add to `~/.hermes/config.yaml` under `mcp.servers`**
(Hermes native MCP = remote `url` form; matches the `odysseus-hermes` stdio
entry shape already in the file):

```yaml
mcp:
  servers:
    cloudflare:             { url: "https://mcp.cloudflare.com/mcp" }
    cloudflare-docs:        { url: "https://docs.mcp.cloudflare.com/mcp" }   # public, no auth
    cloudflare-bindings:    { url: "https://bindings.mcp.cloudflare.com/mcp" }
    cloudflare-builds:      { url: "https://builds.mcp.cloudflare.com/mcp" }
    cloudflare-observability: { url: "https://observability.mcp.cloudflare.com/mcp" }
```

Restart Hermes to load them. They require **Cloudflare OAuth** — inert until a
CF token/account is present. If you need to actually edit DNS (e.g. point a
domain at a deploy), pass a `CLOUDFLARE_API_TOKEN` (Zone:DNS edit) rather than
relying on the MCP OAuth flow.

**Skills install:** the doc's `npx skills add cloudflare/skills --global`
does NOT work — the `skills` CLI is PromptScript-based and rejects `--global`
("does not support global skill installation"). Use the local form:
`npx -y skills add cloudflare/skills --skill '*' --yes` (writes into the
current project's `.agents/skills/`, not global). For Hermes, prefer consuming
the existing `cloudflare-deploy` skill + the MCP servers above; the upstream
`cloudflare/skills` repo is supplementary.

## Agent-executed CF setup — pitfalls & recipes

**MCP servers can't be auto-added by the agent.** The runtime blocks writing
`~/.hermes/config.yaml` (security-sensitive). Hand the 5-server snippet to the
user to apply via `hermes config` (or direct edit + Hermes restart).

**DNS records + `wrangler pages deploy` require a token.** Needs
`CLOUDFLARE_API_TOKEN` (scopes: `Zone:Zone:Read`, `Zone:DNS:Edit`,
`Account:Cloudflare Pages:Edit`) or `wrangler login` OAuth. No token → cannot
run; do NOT fabricate the result. User refuses to paste tokens in chat — use
the file-drop pattern (gitignored `chmod 600` `.env`, then `source .env`).

**DNS via REST API (works with Global API Key — no dashboard needed):**
```bash
H="X-Auth-Email: you@example.com"; K="X-Auth-Key: $CLOUDFLARE_API_KEY"
ZONE=<zone_id>   # GET /zones?name=domain.ninja → id
# list + delete stale (e.g. parking A/CNAME records):
curl -s "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records" -H "$H" -H "$K"
curl -s -X DELETE "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records/<id>" -H "$H" -H "$K"
# add proxied CNAME @ + www → pages target:
curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records" -H "$H" -H "$K" -H "Content-Type: application/json" -d '{"type":"CNAME","name":"domain.ninja","content":"proj.pages.dev","proxied":true}'
```
Stale Porkbun parking records (`A` → `207.207.210.x`, `CNAME *.`/`www` →
`pixie.porkbun.com`) must be DELETED first or the add fails with `81053
duplicate`. Apex `@` as CNAME is allowed by Cloudflare (it flattens).

**Browser / CloakBrowser cannot act on the authenticated Cloudflare dashboard.**
CloakBrowser is for public-site capture, not logged-in UI. Use the API token,
not UI automation. Vision/OCR is also often unavailable (no image-model key) —
don't promise to "read the token from a screenshot."

**`wrangler` reads `CLOUDFLARE_API_TOKEN` from the SHELL env**, not from a
Next.js `.env`. Must `source .env` before `wrangler`/`curl` calls.

**`wrangler pages deploy` does NOT auto-create the project.** It errors
`The Pages project "X" does not exist` and aborts. You MUST create it first:
`npx wrangler pages project create X --production-branch main` (note:
`--production-preview` is NOT a valid flag — use `--production-branch`). Then
deploy. (The SKILL's older note "first deploy creates the project" is wrong.)

**Pages serving 404 trap (hit in prod):** a project can upload 53 files,
list as "Production", yet serve **404 on EVERY route including static assets**
(`favicon.ico`). The deployment is uploaded but not actually served. API/CLI
"promote" endpoints returned no-ops (`success: None`) and the dashboard
Promote button is the only reliable fix — which needs a live CF session
(none available headlessly; see Browser note). **Recommendation: use Workers
(OpenNext) instead of Pages for Next.js** — it avoids this serving-state
quirk. See `references/pages-404-and-workers-pitfalls.md`.

**Next.js → Workers via OpenNext (preferred over Pages):**
```bash
bun add -d @opennextjs/cloudflare
npx @opennextjs/cloudflare migrate    # scaffolds wrangler.jsonc + open-next.config.ts; REFUSES if wrangler.toml exists → delete it first
```
`wrangler.jsonc` `main` = `.open-next/worker.js`, `nodejs_compat`. Then
`npx @opennextjs/cloudflare build && npx @opennextjs/cloudflare deploy`
(reads `CLOUDFLARE_API_KEY` + `CLOUDFLARE_EMAIL`).

**OpenNext build breakage — Node 24 + Bun (hit in prod):** OpenNext's
bundler fails with `Invalid alias name: "next/dist/compiled/..."` under
Node 24 + Bun. Version-pinning Next (16→15.5→15.4) did NOT fix it — it's the
Node runtime, not Next. No version manager was present to drop to Node 20/22.
If you hit this, either downgrade the host Node to 20/22, or fall back to
Pages (despite the 404 trap) / a non-Cloudflare Node host.

**Next 15 ESLint fails the build:** Next 15 runs ESLint during `next build`
(Next 16 does not). Pre-existing lint errors (purity, setState-in-effect,
`<a>` vs `<Link>`) then abort the build. Fix: `eslint: { ignoreDuringBuilds:
true }` in `next.config.ts` (lint still runs via `bun run lint`).

**When Pages AND Workers both fail → use a Cloudflared Tunnel (proven
resolution).** If Pages serves 404 (`status: None`) AND OpenNext Workers
breaks on the host (Node 24 + Bun → `next/dist/compiled/*` alias errors, no
version manager to drop Node), STOP fighting CF build tooling. Run the app as
a plain Next.js prod server and expose it through a `cloudflared` tunnel —
Cloudflare handles DNS + SSL + proxy; the app is just a Node server. This is
the path that actually shipped `socialskills.ninja`. See
`references/cloudflared-tunnel-recipe.md` for the exact, verified commands.

**cloudflared run syntax trap:** `--config` is a `tunnel` subcommand flag,
NOT `run`'s. Wrong: `cloudflared tunnel run --config X` → "flag provided but
not defined: -config". Right: `cloudflared tunnel --config X run`.

**Next.js → Cloudflare Pages recipe (older; prefer Workers above):**
```bash
bun add -d wrangler @cloudflare/next-on-pages
```
`next.config.ts`:
```ts
import { setupDevPlatform } from "@cloudflare/next-on-pages/next-dev";
setupDevPlatform();   // dev parity with Pages; no-op off-Cloudflare
```
`wrangler.toml` (Pages — keep minimal; `pages_build_command`/
`pages_dev_command` are NOT valid top-level keys, wrangler warns + ignores them):
```toml
name = "social-skills"
compatibility_date = "2025-01-01"
pages_build_output_dir = ".vercel/output"   # Next-on-Pages emits here after `next build`
```
Deploy flow: `bun run build && wrangler pages deploy --project-name social-skills`.
First deploy creates the Pages project and returns a `*.pages.dev` URL; point
the zone's `@` + `www` CNAME records (proxied 🧡) at it.

**Token `not_before` trap (hit in prod):** `/user/tokens/verify` returns
`status: active` for any well-formed token even when the `not_before` field
is in the future. The actual API endpoints (`/zones`, etc.) enforce
`not_before` and return `code 9109 "Invalid access token"` (sometimes
`9103`) until that timestamp. The user has hit this with a freshly created
`cfut_*` token that read active but returned 403 on every zone call. Always
read `not_before` from the verify response and check it against the current
date before relying on a token. If `not_before > now`, the token is not
usable yet — do not retry, do not assume a misconfiguration; wait or get a
different token.

**Token permission trap (hit in prod):** `wrangler whoami` succeeding does
NOT mean the token can deploy — `whoami` only needs read. `wrangler pages
deploy` needs `Account:Cloudflare Pages:Edit`. A too-narrow token fails at the
`/accounts/<id>/pages/projects` call with `Authentication error [code: 10000]`
(not an obvious perm message). Fix: edit the token in dash → add
`Account → Cloudflare Pages → Edit` (+ `User → Memberships → Read` to silence a
membership warning). Token VALUE is unchanged, so no re-paste needed.
**Do NOT trust `/user/tokens/verify`** to validate a deploy token — it returns
`Invalid API Token` for account-scoped tokens even when they work fine for
`whoami`/deploy. Rely on `wrangler whoami` + an actual API call.

## Troubleshooting

### Escalated Network Access

If deployment fails due to network issues (timeouts, DNS errors, connection resets), rerun the deploy with escalated permissions (use `sandbox_permissions=require_escalated`). The deploy requires escalated network access when sandbox networking blocks outbound requests.

Example guidance to the user:

```
The deploy needs escalated network access to deploy to Cloudflare. I can rerun the command with escalated permissions—want me to proceed?
```