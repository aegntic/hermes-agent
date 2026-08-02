# Cloudflare DNS & API Tokens — gotchas from real sessions

Concrete patterns that bite when working with the Cloudflare API. Each
entry names the trap, the symptom, and the cheapest fix.

## Tunnel records are typed `Tunnel`, not `CNAME`

The Cloudflare dashboard shows two rows for a tunnel-bound hostname that
look like CNAMEs (Name: apex/www, Type: CNAME-ish, Content: friendly
tunnel name). They are not CNAMEs. They are `Tunnel` typed records that
bind the hostname to a named tunnel.

- `GET /zones/{id}/dns_records?type=CNAME` returns zero matches.
- `POST` a CNAME with the same name fails with `code: 81053, "An A, AAAA,
  or CNAME record with that host already exists"`.
- The dashboard's `Content` column shows the tunnel name (e.g.
  `social-skills`), not the underlying `<tunnel-id>.cfargotunnel.com`
  host. Searching the DOM for `cfargotunnel.com` will not find the
  records even though they are tunnel records.

**Fix:** list with `GET /zones/{id}/dns_records?per_page=50` and filter on
`r.type === "Tunnel"` server-side. When replacing them, delete the Tunnel
records (and any A/AAAA for the same name) first, then POST the new
records.

## Cloudflare API tokens: shapes and authentication

Three different things, three different auth patterns. Sending the wrong
one returns `code: 6111, "Invalid format for Authorization header"` or
`code: 9109, "Invalid access token"`.

| Shape | Pattern | Auth |
|---|---|---|
| Scoped token | `cfat_...` or `cfut_...` (40+ chars) | `Authorization: Bearer <token>` |
| Legacy Global API Key | 37-char hex | `X-Auth-Email: <email>` + `X-Auth-Key: <key>` (NO `Authorization` header) |
| User API key | `Bearer <hex>` + email | Both work; prefer scoped |

**`/user/tokens/verify` returns `status: "active"` even when the token
hasn't activated yet.** It does not check the `not_before` field. The
`not_before` is enforced on real API calls. Symptom: token verify
succeeds, but `GET /zones` returns `403, code 9109, "Invalid access
token"`. Diff the verify response:

```json
{
  "result": {
    "id": "...",
    "status": "active",
    "not_before": "2026-08-31T00:00:00Z",
    "expires_on": "..."
  }
}
```

If `not_before` is in the future, the token is not yet usable. No
workaround from the API side. Wait or create a new token with
`not_before <= now`.

**`expires_on` is enforced.** A 14-day token will fail after day 14 even
if the verify endpoint is not consulted.

## DNS record coexistence

Cloudflare enforces "one record per name per overlapping type". The
specific rules:

- A name can have many CNAMEs, but only if the target resolves to the
  same address family and the names don't overlap. (Edge case; usually
  one CNAME per name.)
- A name cannot have BOTH a CNAME and an A record. The API will refuse
  the second one.
- A name cannot have two A records with the same name and content. (You
  can have two A records for the same name with different content, e.g.
  for round-robin.)
- When swapping a CNAME→A or A→CNAME, delete the existing record first.
  The POST will return `code: 81053`.

**Recovery pattern when blocked:** list records, delete the blocking
one(s), then POST the replacement. No bulk-swap API; one delete + one
create is the minimum.

## Proxy state and Vercel hosting

If the destination is Vercel (or any non-Cloudflare origin that
proxies/terminates TLS), proxy the DNS record OFF (grey cloud). Vercel
needs to see the real client IP and serve its own cert. Proxying ON
(orange cloud) terminates at Cloudflare, which breaks Vercel's
certificate provisioning and origin verification.

**Test:** after DNS change with proxy off, `dig +short <name> @1.1.1.1`
returns the literal IP (e.g. `76.76.21.21`). With proxy on, the same
query returns Cloudflare anycast IPs (e.g. `104.21.x.x`).

## Reading the architecture from DNS alone

Before deleting a record, list ALL records for the zone and ask:
"is this record the only public path to a backend?" Patterns that
indicate yes:

- Both apex and www bound to the same tunnel.
- A single tunnel that fronts multiple services.
- The deploy target is on Fly.io, Render, or Railway (those platforms
  typically use Cloudflare Tunnel for ingress, not Worker routes).

**Defensive move:** when in doubt, add a new record (A or CNAME) BESIDE
the existing one and validate the new path serves the new origin before
deleting the old. Belt and braces; never delete the only known good
path until the new one is proven.
