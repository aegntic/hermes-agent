---
name: cloudflare-dns-ops
description: Cloudflare DNS repoint, tunnel prune, A/CNAME swap.
---

# Cloudflare DNS & Zone Ops

For any task that changes where a Cloudflare-managed domain points — workers,
pages, tunnels, A/CNAME swaps, proxied toggles, www→apex 301. Distinct from
`cloudflare-deploy` (which is about pushing code) and `cloudflare-one` (Zero
Trust / SASE). This skill is about **the routing layer under the deployment**.

## The single most important first step

**Before deleting a record, editing an A, or claiming a Worker route is wrong,
read the live routing state on the zone.** Three sources, in order:

1. `~/.cloudflared/config.yml` on the host — tells you whether the zone is
   fronted by a Cloudflare Tunnel (ingress rules list the actual backend
   service) or by a Worker route or by raw A/CNAME records. This is the
   fastest disambiguator and lives on the same machine you're working from.
2. `GET /zones/{id}/dns_records` — ground truth of public records. Filter by
   type, look for `cfargotunnel.com` targets (tunnel CNAMEs) vs Worker route
   indicators vs plain A records. A record that resolves to Cloudflare
   anycast IPs (e.g. 104.21.x, 172.67.x) is **not** a real A record — it's
   the orange-cloud proxy in front of an underlying CNAME.
3. Cloudflare dashboard → Workers & Pages → Routes (if you must drive UI) —
   but the API view is canonical.

If the assumed architecture (Worker route + A record) doesn't match what's
actually serving (tunnel CNAMEs), STOP and surface the mismatch to the user
before executing. The wrong plan with a tunnel setup: deleting non-existent
Worker routes is a no-op; flipping an A record that's actually a CNAME leaves
the tunnel still serving.

## Disambiguating architectures

| Symptom (dig / curl headers)                              | Likely architecture         | Next move |
|-----------------------------------------------------------|------------------------------|-----------|
| `cf-cache-status`, `cf-ray`, no `x-vercel-id`             | Cloudflare in front (Worker, tunnel, or proxy) | Read config + DNS, don't assume Worker |
| `x-vercel-id` present, `server: Vercel`                   | Vercel is origin             | Only need to flip DNS to point at Vercel IPs |
| Cloudflare anycast IPs in `dig +short @1.1.1.1` but a `cfargotunnel.com` CNAME upstream | **Tunnel** — not a Worker, not a real A | Delete the two public-hostname CNAMEs, not a Worker route |
| A record with 76.76.21.21                                  | Vercel root, orange-cloud OFF | Correct for Vercel apex; confirm `proxied:false` in API |

**Vercel-specific gotcha:** when repointing from Cloudflare to Vercel, the
two A records for `@` and `www` must be `proxied:false`. Orange cloud would
terminate TLS at Cloudflare and break Vercel's edge cert (Vercel needs to
see the real client IP and serve its own cert).

## Standard repoint procedure (API path)

Minimal scope: `Zone:DNS:Edit` on the target zone only. Do NOT grant
`Account:Tunnel:Edit` unless the user explicitly asked to prune the tunnel
itself — usually the user wants the tunnel + its backend kept running, just
made unreachable from the domain.

```bash
# Token lives in /home/ae/.env as CF_API_TOKEN, chmod 600, sourced — never paste in chat.
set -a; source /home/ae/.env; set +a

ZONE=$(curl -s -H "Authorization: Bearer $CF_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/zones?name=socialskills.ninja" | jq -r '.result[0].id')

# List CNAMEs, find the tunnel records (targets ending in cfargotunnel.com)
curl -s -H "Authorization: Bearer $CF_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records?type=CNAME" | jq

# Delete ONLY the cfargotunnel.com records. Idempotent: match by name+target.
for rec in $(...); do
  curl -s -X DELETE -H "Authorization: Bearer $CF_API_TOKEN" \
    "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records/$rec"
done

# POST new A records. proxied:false for Vercel/most external origins.
curl -s -X POST -H "Authorization: Bearer $CF_API_TOKEN" -H "Content-Type: application/json" \
  -d '{"type":"A","name":"@","content":"76.76.21.21","proxied":false,"ttl":1}' \
  "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records"
```

## Verification ladder

After the swap, verify in this order — each rung is independent:

1. `dig +short @1.1.1.1 socialskills.ninja` — should return the new IP (76.76.21.21 for Vercel), not a Cloudflare anycast IP and not a `cfargotunnel.com` CNAME.
2. `curl -sI https://socialskills.ninja` — `server: Vercel` and presence of `x-vercel-id` confirms the new origin is serving. `cf-ray` + `cf-cache-status` is fine; it just means Cloudflare is still in the path. Missing `x-vercel-id` + still-seeing-old-content = tunnel CNAMEs weren't fully deleted (or TTL hasn't expired).
3. `curl -s https://socialskills.ninja | grep <theme-marker>` — confirms the *new build* is being served, not a cached old one. Use a project-specific marker (a unique class, comment, or `<meta>` token).
4. `curl -sI https://www.socialskills.ninja` — should 301 to apex. If it doesn't, the www→apex redirect is the origin's job (Vercel does this by default once the apex A + www A are both pointing at it).

Don't claim "done" until at least rung 1 + 2 confirm. Rung 3 is the only one
that proves the new content is actually reaching the user, not just that
DNS is pointing somewhere.

## Risk window

Repoint = brief outage between record deletion and propagation. The user
must acknowledge it. Typical Cloudflare propagation: seconds for proxied
records, up to TTL for unproxied (set `ttl:1` / "Auto" for fastest cutover
if downtime matters). The tunnel + the upstream service (Fly.io, etc.) keep
running during the window — they just become unreachable from the domain.
Once the A records are live, the next dig should show the new IP and the
tunnel public-hostnames can be cleaned up at the user's leisure (out of
scope unless asked).

## What this skill is NOT

- Not for Cloudflare Workers / Pages code deploys — that's `cloudflare-deploy`.
- Not for Zero Trust / Access / WARP / Tunnel-as-product (the user-facing
  feature, not the DNS plumbing) — that's `cloudflare-one`.
- Not for domain registration / registrar transfers — that's a Porkbun/registrar
  concern, separate from Cloudflare the DNS host.

## Pitfalls

- **`proxied:true` to Vercel = broken.** Orange cloud terminates TLS at CF;
  Vercel can't see the real origin, cert mismatch. Always `proxied:false`
  for external SaaS origins (Vercel, Netlify, Fly, Render).
- **Cloudflare anycast IPs in `dig` are not A records.** They're the proxy
  in front of a CNAME. If you see 104.21.x or 172.67.x and the dashboard
  shows no A record, the real record is a CNAME — likely a tunnel. Look at
  `~/.cloudflared/config.yml` to confirm.
- **Apex `@` A records can't be CNAMEs at the zone apex** (DNS spec, not
  Cloudflare's rule). To CNAME the apex, use Cloudflare's CNAME flattening
  or just use A records.
- **Tunnel public hostnames persist after the tunnel is "deleted" from
  memory.** The DNS records are separate from the tunnel resource itself.
  Deleting the tunnel doesn't auto-delete the CNAMEs.
- **Dashboard says "no Workers on this zone" ≠ no routing.** Workers, tunnels,
  and DNS records are three independent routing layers. Any one of them can
  serve traffic for the zone.
