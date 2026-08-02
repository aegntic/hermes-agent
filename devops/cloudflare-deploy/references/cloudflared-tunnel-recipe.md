# Cloudflared Tunnel — verified recipe (when Pages + Workers both fail)

Use this when Cloudflare Pages serves 404 on every route (deployment
`status: None`, promote is a no-op) AND OpenNext Workers breaks on the host
(Node 24 + Bun → `next/dist/compiled/*` alias errors, no version manager to
drop Node). Run the app as a plain Next.js prod server and expose it through a
tunnel. Cloudflare handles DNS + SSL + proxy.

## 1. Build + start the prod server (any free port)

```bash
export NODE_ENV=production
bun run build
# background: NODE_ENV=production ./node_modules/.bin/next start -p 3200
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3200/   # expect 200
```

Verify it's YOUR app (title/content), not a sibling server on another port —
a different app (e.g. aedex) may already be listening on :3000/:3100 on the
same host. Confirm `ls -l /proc/<pid>/cwd` matches your repo before trusting
the port.

## 2. Create the tunnel (Global API Key auth)

```bash
set -a && source .env && set +a
export CLOUDFLARE_API_KEY="$CLOUDFLARE_API_TOKEN"   # .env held key here
export CLOUDFLARE_EMAIL="you@example.com"
unset CLOUDFLARE_API_TOKEN
cloudflared tunnel create social-skills
# → writes /home/ae/.cloudflared/<uuid>.json ; note the tunnel id
```

## 3. Config + run

`~/.cloudflared/config.yml`:
```yaml
url: http://localhost:3200
tunnel: <tunnel-uuid>
credentials-file: /home/ae/.cloudflared/<tunnel-uuid>.json
ingress:
  - hostname: socialskills.ninja
    service: http://localhost:3200
  - hostname: www.socialskills.ninja
    service: http://localhost:3200
  - service: http_status:404
```

Run (NOTE flag position — see trap below):
```bash
cloudflared tunnel --config /home/ae/.cloudflared/config.yml run
```
Expect log: `Registered tunnel connection ... protocol=quic`.

## 4. Point DNS at the tunnel (proxied)

**WARNING — tunnel CNAMEs are the only public ingress to the backend.** Before
deleting any DNS record on a zone, check what depends on it. Deleting the
tunnel CNAMEs that route `domain.com` → `<tunnel>.cfargotunnel.com` will sever
the only public path to the backend app; restoring them later is fine, but
the user sees a broken site in between. The Cloudflare dashboard shows tunnel
records as `Type: Tunnel` (not `CNAME`) with the friendly tunnel name as
content, which is easy to mis-read as a UI label rather than the load-bearing
routing entry it actually is. API listing with `?type=CNAME` does return them
(their underlying type is CNAME); just be sure to inspect by name match, not
visual record-type alone.

Delete any stale CNAME/A records first (Porkbun parking `A`→`207.207.210.x`
or `CNAME`→`pixie.porkbun.com` cause `81053 duplicate`). Then:
```bash
ZONE=<zone_id>; TUN=<tunnel-uuid>; TGT="$TUN.cfargotunnel.com"
H="X-Auth-Email: $CLOUDFLARE_EMAIL"; K="X-Auth-Key: $CLOUDFLARE_API_KEY"
curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records" \
  -H "$H" -H "$K" -H "Content-Type: application/json" \
  -d "{\"type\":\"CNAME\",\"name\":\"socialskills.ninja\",\"content\":\"$TGT\",\"proxied\":true}"
# repeat for name "www"
```

## 5. Verify

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://socialskills.ninja/
curl -s -o /dev/null -w "%{http_code}\n" https://socialskills.ninja/journey
# expect 200 / 200
```

## Traps
- `cloudflared tunnel run --config X` → "flag provided but not defined:
  -config". Correct: `cloudflared tunnel --config X run`.
- Tunnel process exits silently if the flag is wrong — check `ps`/`cloudflared
  tunnel info` to confirm it's alive (QUIC connections registered).
- Run the server AND tunnel under a process manager (systemd/tmux) for
  durability, not a bare interactive shell.
