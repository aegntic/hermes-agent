---
name: cloudflare-dns-repoint
description: Repoint a Cloudflare-Tunnel or Worker-routed domain.
---

# Cloudflare DNS Repoint Workflow

The "delete the Worker route + edit A records" mental model is wrong when the domain is fronted by a **Cloudflare Tunnel**. Tunnel-managed domains use **CNAMEs pointing at `<tunnel-id>.cfargotunnel.com`**, not A records. Diagnose before touching DNS.

## 1. Diagnose the current routing

```bash
curl -sS -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/dns_records?per_page=50" \
  | jq '.result[] | {name, type, content, proxied}'
```

| Pattern | Means | To repoint |
|---------|-------|-----------|
| A/AAAA → real IPs | Direct DNS | Edit the A/AAAA targets |
| CNAMEs → `<id>.cfargotunnel.com` | Cloudflare Tunnel | Delete CNAMEs, add A records |
| Worker routes in dash → Workers & Pages | Worker script fronting zone | Delete the route in Worker Settings → Domains & Routes |

**Tunnel CNAMEs and Worker routes are different layers.** Worker routes never appear in DNS records. Tunnel CNAMEs are in DNS but route through `cfargotunnel.com`, not via Worker script.

## 2. Token format: scoped API token vs Global API Key

| Format | Length | Auth header |
|--------|--------|-------------|
| **Scoped API token** | 40+ chars, often `cfat_` prefix | `Authorization: Bearer <token>` |
| **Global API Key** | 37 hex chars exactly | `X-Auth-Email: <email>` + `X-Auth-Key: <token>` |

Mix them and you get code 6111 ("Invalid format for Authorization header") with a Global Key in Bearer, or 9103 ("Unknown X-Auth-Key or X-Auth-Email") if you guessed the wrong email with a Global Key. The `CLOUDFLARE_*_ACC_ID` style variable is the **account ID** (32 hex), not the user email — you need the email separately for Global Key auth.

**Recommendation**: always use a **scoped API token** (Create Token → "Edit zone DNS" template, scoped to a single zone). Least-privilege, rotatable, works with `Authorization: Bearer` only. Global Keys are account-wide and shouldn't be in `.env` for automation.

## 3. The 5-step repoint (scoped token)

```python
import json, urllib.request

TOKEN = "..."          # scoped, cfat_ prefix
ZONE  = "socialskills.ninja"
APEX  = "76.76.21.21"  # new origin IP

def api(method, path, body=None):
    req = urllib.request.Request(
        f"https://api.cloudflare.com/client/v4{path}",
        data=json.dumps(body).encode() if body else None, method=method)
    req.add_header("Authorization", f"Bearer {TOKEN}")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, json.loads(r.read())

_, d = api("GET", f"/zones?name={ZONE}")
zone_id = d["result"][0]["id"]

_, d = api("GET", f"/zones/{zone_id}/dns_records?type=CNAME")
for r in d["result"]:
    if "cfargotunnel.com" in r["content"]:
        api("DELETE", f"/zones/{zone_id}/dns_records/{r['id']}")

for name in ("@", "www"):
    api("POST", f"/zones/{zone_id}/dns_records", {
        "type": "A", "name": name, "content": APEX,
        "proxied": False, "ttl": 1,
    })
```

## 4. Why `proxied: false`?

If the new origin is Vercel/Fly/Render/Netlify, they need the real client IP and to serve their own cert. Orange-cloud proxying terminates TLS at Cloudflare's edge and re-proxies, which strips the real client IP and breaks ACME cert issuance. Turn orange-cloud **on** only when the origin is intentionally a back-end you want to shield.

## 5. Tunnel stays alive, domain only goes dark

`cloudflared` keeps running; the origin (e.g. `social-skills.fly.dev`) keeps serving. You only deleted the public DNS records pointing at the tunnel. Window of downtime is just DNS TTL (1–5 min usually).

## Pitfalls

- **Don't `dig` a tunnel-proxied domain and expect the real origin IP.** Orange-cloud returns CF anycast IPs, not the tunnel's backend.
- **`dig` shows the literal A target after CNAME deletion** when `proxied: false`. If `proxied: true`, you still see CF anycast IPs.
- **`curl -I` shows CF headers regardless** of proxied flag — `cf-cache-status`, `cf-ray` are added at the edge. Not evidence the record is wrong.
- **Vercel 301s `www` → apex** once both are verified. No separate redirect record needed.
- **`.env` may have prose/example blocks** alongside real `KEY=value` lines. Cloudflare example tokens in comments (`cfat_xxx`) are not usable secrets — parse only lines starting with a valid identifier.
- **"Apex serves the new build" ≠ "site is working."** Before deleting the tunnel records, confirm the new origin actually serves every path the old one did. Front-end static HTML coming back at 200 with the right hero copy proves the marketing page works — it does NOT prove `/api/*`, auth-gated routes, or the app surface still works. Static-export deploys (Vercel `output: 'export'`, or a project that only includes `/` and a few static pages) will 404 on every `/api/*` path. Always probe a known dynamic route after the cutover: `curl -I https://<domain>/api/health` or `/me` or whatever the backend's liveness path is. If you didn't know the backend's full route surface, **find it before the cutover** (`find src/app -name 'route.ts'`, `grep -r "fetch(" src/`, look at `fly.toml` / Dockerfile). Tunnel record deletion severs the only public path to the backend; if the new origin doesn't serve those routes, the app is offline until you restore.
- **Always offer the restore path before destructive edits.** If the new origin is unknown / unverified, the cheapest insurance is: write a "delete + restore" pair and present it before running either. Once a load-bearing tunnel record is gone, restoring it is still cheap (one API call), but only if you kept the previous state readable (the `cf_repoint.py` / `cf_restore.py` pattern in this session's `/tmp/`). Better: do the A-record POSTs as a dry-run / two-pass — POST A records first, verify origin serves the full surface, THEN delete the tunnel CNAMEs. The brief overlap is safe (tunnel returns Fly-origin content for a few seconds, then DNS settles).
