# Quick Tunnels vs Named Tunnels

## Observed Failure Modes (2026-07 sessions)
- Quick tunnels frequently die with:
  - QUIC "timeout: no recent network activity"
  - "failed to run the datagram handler"
  - "failed to accept incoming stream requests"
  - Graceful shutdown on SIGTERM when parent process killed
  - "Connection terminated" + "no more connections active and exiting"
- Public curls often 000/404 even when tunnel log says registered.
- DNS propagation / reachability can lag 30-120s after start.
- No uptime guarantee; subject to Cloudflare terms.

## Recovery Pattern
```bash
pkill -f 'cloudflared tunnel --url' 2>/dev/null || true
sleep 1
cloudflared tunnel --url http://127.0.0.1:3000 --no-autoupdate > /tmp/muse-tunnelN.log 2>&1 &
sleep 8-10
new_url=$(rg -o 'https://[a-z0-9-]+\.trycloudflare.com' /tmp/muse-tunnelN.log | tail -1)
# update .env.local
sed -i "s|^NEXT_PUBLIC_BASE_URL=.*|NEXT_PUBLIC_BASE_URL=$new_url|" .env.local
# restart Next so it picks up
pkill -f 'next dev' 2>/dev/null || true
npm run dev > /tmp/next.log 2>&1 &
```

## When to Use Named Tunnel
For any work that must survive restarts, long-running income path, or sticky domain:
```bash
cloudflared tunnel create muse-studio
cloudflared tunnel route dns muse-studio muse.aegntic.ai
cloudflared tunnel run muse-studio   # or as systemd service
```
Update BASE_URL to the stable domain.

## Quick Tunnel Usage Rules
- Only for short test windows.
- Always capture URL from log immediately after start.
- Monitor with periodic curl or expect restarts.
- Never rely on one for production delivery.
- After Next or origin restart, tunnel may need full restart.

## Integration with Muse Stack
- Always set NEXT_PUBLIC_BASE_URL after tunnel start and restart Next.
- Health endpoint should surface current base_url for verification.
- FS job queue + Comfy loop makes pure Pages/Workers unsuitable — tunnel to local is the practical path.
