---
name: cloudflare-dns-routing
description: "Use when repointing a Cloudflare-hosted domain."
---

# Cloudflare DNS + Routing Operations

A zone is not just a list of records. It's a stack of **load-bearing routing layers** — DNS records, Cloudflare Tunnel bindings, Worker routes, and Page Rules — and deleting one without checking the others will break production silently.

This skill encodes the workflow for safe DNS repoint, the four routing layers, and the failure modes that are easy to miss.

## The four routing layers (in lookup order)

When a request hits `example.com`, Cloudflare resolves in this order:

1. **DNS records** (`A`, `AAAA`, `CNAME`, `Tunnel`) — point to an origin or tunnel.
2. **Tunnel bindings** — public-hostname entries on a `cloudflared` tunnel, configured via `~/.cloudflared/config.yml` and registered in the dashboard. Show up in DNS UI as `Type: Tunnel` with the friendly tunnel name in `Content` (not the underlying `*.cfargotunnel.com` host).
3. **Worker routes** — `*example.com/*` or path-pattern bindings to a Workers script.
4. **Page Rules / Redirect Rules** — last-resort overrides.

**Before you touch ANY record, run `dig +short example.com @1.1.1.1` and `dig +short www.example.com @1.1.1.1`. The IPs/CNAMEs you get back are the live truth — they reveal which layer is currently active. If the answer is a Cloudflare anycast IP (104.x or 172.67.x), there's a routing layer (tunnel, Worker, proxy) in front, and you cannot reason about the change from the records alone.**

## The load-bearing-record trap (read this first)

**DNS records, tunnel bindings, and Worker routes are load-bearing by default.** A domain's "Vercel serves the wrong build" can be:

- A stale Worker route still intercepting
- A stale Tunnel binding still proxying to a fly.io app
- A `Cache-Control: public, max-age=...` from the old origin that Cloudflare's edge is honoring
- A `next.config.js` rewrite on the *new* origin that re-maps the path

**Before you delete any record, ask: "is anything behind this?"** If it's a CNAME to a tunnel → that tunnel has running services. If it's a Worker route → the Worker might be the production frontend. If it's an A record pointing to the old origin → that origin might still serve authenticated API routes that the new stack doesn't.

**Standard pre-flight before destructive DNS changes (MANDATORY, run all four):**

```bash
# What's currently serving?
dig +short example.com @1.1.1.1
dig +short example.com @8.8.8.8
curl -sI https://example.com 2>&1 | grep -iE 'server:|via:|x-vercel|fly-request|age|cache-control'

# What tunnels exist?
cat ~/.cloudflared/config.yml 2>/dev/null
fly status --app <name> 2>/dev/null
```

**Hard pre-flight gate (do not skip):**

Before any destructive DNS action — delete, change, or replace — answer these four questions in writing (in your reply, not just in your head):

1. **Which routing layer is currently serving the request?** DNS, tunnel, Worker, or Page Rule? (Check the response headers above for `via:`, `server:`, `x-vercel-id`, `fly-request-id`.)
2. **What is behind that layer?** Is the tunnel's origin running? Is the Worker deployed and current? Is the Vercel/Fly project the *full* app, or just a partial/marketing-only deploy?
3. **Does the new target serve EVERY route the old target served?** (Especially API routes, server actions, anything under `/api/*`. A Vercel marketing-only deploy does NOT serve API routes from the old tunnel target.)
4. **What is the rollback?** If the new target fails, can you re-add the deleted records from history in under a minute? If not, you're gambling.

**If any answer is "I don't know" or "probably"** → stop, get the answer, then act. A 5-minute investigation is cheaper than a 5-hour outage.

**If `via: 1.1 fly.io` or `server: cloudflare` with no obvious origin** → a tunnel is in front. **Do not delete the tunnel record** until you've confirmed the new origin serves every route the tunnel currently routes to. This includes:
- The homepage / marketing pages
- Every API route under `/api/*` on the old origin
- Server actions and server components
- Auth flows
- Webhook receivers
- File upload endpoints

A Vercel project that renders `/` but 404s on `/api/*` is NOT a replacement for a tunnel pointing at a full Next.js server. The tunnel is the only public path to those API routes until the new origin covers them.

## Symptom-to-cause anti-pattern (read this)

**"Old content serving" is almost never a DNS / routing problem.** It's almost always one of:

1. **The origin is running a stale build.** Check `fly releases` (or `vercel ls`) and compare the running commit to `main`. Most "old build" reports are this.
2. **Browser cache.** `x-nextjs-cache: HIT` or `Age: NNNN` in response headers. The user is seeing their own browser cache, not the live site. Hard refresh / private window.
3. **Origin-level cache.** Prerendered HTML / RSC cache that survived a deploy. The deploy succeeded but the cache is stale.
4. **CDN edge cache.** Cloudflare's edge or Vercel's edge holding a stale prerender.

Before touching DNS, check the origin's deploy state. A `fly deploy` or `vercel --prod` is a 5-minute fix and preserves every other layer of the system intact. Deleting tunnel records to "repoint to the new build" severs the API layer if the new build is front-end-only.

**The pattern to internalize:** if the user reports "old content" and DNS looks fine, the answer is in the origin's deploy state, not the routing layer.

## Token shapes (Cloudflare API auth)

There are three token shapes and they need different auth headers:

| Token | Shape | Header |
|---|---|---|
| **Scoped API token** | 40 chars, often `cfat_...` or `cfut_...` prefix | `Authorization: Bearer <token>` |
| **Global API Key** | 37 hex chars, no prefix | `X-Auth-Key: <key>` + `X-Auth-Email: <email>` (NOT Bearer) |
| **Legacy / R2 / Account tokens** | various | varies — check the dashboard |

**Verification gotcha:** `GET /user/tokens/verify` returns `status: active` for tokens that are scheduled-but-not-yet-active (have a `not_before` in the future). The endpoint does **not** check `not_before`. Zone APIs DO check it — they return `403 code 9109 "Invalid access token"`. The fix is to read `result.not_before` and confirm it's `<= now` before trusting the verify.

```python
import urllib.request, json
TOKEN = "..."
req = urllib.request.Request("https://api.cloudflare.com/client/v4/user/tokens/verify")
req.add_header("Authorization", f"Bearer {TOKEN}")
data = json.loads(urllib.request.urlopen(req).read())
not_before = data["result"]["not_before"]  # ISO timestamp
# If not_before is in the future, every zone call will 403.
```

## Tunnel vs CNAME in the dashboard

A Cloudflare Tunnel public-hostname binding shows in the DNS UI as:

- **Type**: `Tunnel` (not `CNAME`)
- **Name**: `example.com` or `www`
- **Content**: the **friendly tunnel name** (e.g. `social-skills`), not `*.cfargotunnel.com`
- **Proxy**: orange cloud (always, when active)

The underlying DNS resolution is still CNAME to `<tunnel-id>.cfargotunnel.com`, but you cannot see that from the dashboard — you have to `dig` for it.

**Implication for API scripts:** if you write `GET /zones/{id}/dns_records?type=CNAME` to find tunnel bindings, you'll get nothing. Query with no `type` filter (or all types) and look for `Type: Tunnel`.

## Repointing a domain from tunnel to a new host (e.g. Vercel)

When `example.com` is behind a tunnel and you want it served by Vercel (or any other host):

1. **Confirm the tunnel's role.** Read `~/.cloudflared/config.yml` and `fly status` (or whatever origin). If the origin is the *only* path for the app's API routes, the tunnel is load-bearing — replacing it requires the new host to serve those routes.
2. **Add the new host's domains in the new host's dashboard** (Vercel → Settings → Domains → Add). This is a separate step from Cloudflare DNS — Vercel issues its own Let's Encrypt cert.
3. **Delete the tunnel DNS record.** It will fail with code 81053 ("record with that host already exists") if the new A/CNAME record exists for the same name — delete the A first, then the tunnel will lift cleanly. Or delete both in the right order: A record → wait for the CNAME to unstick → re-add.
4. **Add A records at the apex and www** pointing to the new host's IP. For Vercel: `76.76.21.21`. **Set `proxied: false`** (DNS-only / grey cloud) — orange cloud terminates TLS at Cloudflare and breaks Vercel's edge cert chain.
5. **Verify with `dig` from multiple resolvers.** Both `1.1.1.1` and `8.8.8.8` should resolve to the new IP.

## Tunnel recovery recipe (when you deleted too much)

If you deleted the tunnel CNAMEs and the new origin turns out to be front-end-only (missing API routes), the fastest recovery is:

```python
# 1. Find and delete any A records for @ and www on the zone
# 2. Re-add the tunnel CNAMEs (proxied: true, content = "<tunnel-id>.cfargotunnel.com")
```

The tunnel id is in `~/.cloudflared/config.yml` under `tunnel:`. The friendly name (`social-skills`) is what shows in the dashboard's DNS UI, but the API needs the actual tunnel UUID in `<tunnel-id>.cfargotunnel.com` form.

The order matters: A records first, then CNAMEs. If you try to add CNAMEs first while A records exist, you get `code 81053` ("record with that host already exists") and the script appears broken. Sequence:

1. `GET /zones/{id}/dns_records?per_page=50` → list
2. `DELETE` every A record where `name` is `@` or `www` (or the apex + www equivalents)
3. `POST` two CNAMEs: one for `@` and one for `www`, both pointing at `<tunnel-id>.cfargotunnel.com`, `proxied: true`

This recovers the site in under a minute if the tunnel and origin are still running. The tunnel itself and the origin do not need any changes — only the public DNS records that route to it.

## Repro trap: cloning Cloudflare session cookies

Brave (and Chrome) encrypt `Cookies` SQLite with a key derived from the browser binary. A separate Chromium binary (e.g. cloakbrowser) launched against the same profile dir will see the table but cannot decrypt the rows — logins appear to fail with redirects to `/login?redirect_uri=...`.

**Workarounds (in order of preference):**

1. **Use the Cloudflare API instead of the dashboard.** One scoped token, no browser needed.
2. **Re-login inside the new browser.** Gets a fresh session — works for the current session but won't persist across launches.
3. **Copy the profile and accept that OAuth cookies are broken.** Cloudflare's Google-SSO session is tied to encrypted cookies that don't decrypt in the copy. The skill is wrong if it claims copying preserves these.

## Filesystem gotcha: tunneling-token JSON files vs API tokens

`~/.cloudflared/*.json` files contain **tunnel credentials**, not Cloudflare API tokens. They are NOT interchangeable with `Authorization: *** Cloudflare API token. If you need API access, source it from `~/.env` (chmod 600) or env vars, not from the cloudflared config dir.

## Common API gotchas

- `code 81053` ("record with that host already exists") on POST → the A/CNAME for that name already exists. DELETE it first, then POST.
- `code 9109` ("Invalid access token") → token is unscoped, expired, or `not_before` is in the future. Check the token via `/user/tokens/verify` and read `not_before` and `expires_on`.
- `code 9106` ("Missing X-Auth-Email header") on a Global API Key call → you're using Bearer auth, should be `X-Auth-Key` + `X-Auth-Email`.
- `code 6003` / "Invalid format for Authorization header" with `code 6111` → wrong token shape, or trying to use a Global API Key with `Authorization: Bearer`.

## The three-strikes rule (workflow)

**If you make three speculative patches to the same config / script / pipeline and none of them work, stop and ask the user.** Three failed attempts is not "almost there" — it's a signal that the mental model is wrong, the assumption you started with is invalid, or you're on a path that has no working solution in this codebase.

Each failed patch makes the next one riskier: state drifts from known-good, caches and child processes inherit the broken state, and confidence drops. After two failed attempts, the correct move is to revert to the last known-good state, surface what you know and what you don't, and ask. Shipping a third speculative patch is the difference between "agent that helps" and "agent that breaks the build before lunch."

Pattern: write a "last known good" snapshot before any speculative change (`cp file file.bak` or commit to git). After two failed attempts, restore the snapshot before asking. Don't keep iterating on a broken state.

## References

- `references/cloudflare-api-token-shapes.md` — full table of token shapes, prefixes, and required headers
- `references/tunnel-record-types.md` — screenshots and the Type=Tunnel/Content=name-of-tunnel gotcha
- `references/brave-cookie-decryption.md` — why cloakbrowser can't reuse Brave sessions, with reproduction
