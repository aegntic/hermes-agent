# Docker Swarm Operations — Quick Reference

## Rebuild & Restart (after code changes)

```bash
cd /home/ae/AE/01_Laboratory/polymarket-auto/docker
docker compose down
docker compose build --no-cache
docker compose up -d
```

## Status & Logs

```bash
# All container status
docker compose ps

# Tail logs for specific agent
docker logs polyagent-sports --tail 20
docker logs polyagent-tech --tail 20
docker logs polyagent-geopolitics --tail 20
docker logs polyagent-weather --tail 20

# Orchestrator (port 9090 metrics)
docker logs polyagent-orchestrator --tail 10
curl http://localhost:9090/health
curl http://localhost:9090/metrics
```

## Run a test cycle inside a container

```bash
docker exec polyagent-sports python3 -c "
import sys
sys.path.insert(0, '/app')
from swarm_agent import SwarmAgent
import os
pk = os.environ.get('POLYMARKET_PRIVATE_KEY', '')
agent = SwarmAgent('test', 'sports', pk)
agent.run_cycle()
"
```

## Check container environment

```bash
docker exec polyagent-sports env | grep POLYMARKET
docker exec polyagent-sports grep USDC_ADDRESS /app/trade_executor.py
docker exec polyagent-sports grep CLOB_API_URL /app/trade_executor.py
```

## Verify signal detection works

```bash
docker exec polyagent-sports python3 -c "
import sys
sys.path.insert(0, '/app')
from swarm_agent import fetch_markets, detect_edge_signals
markets = fetch_markets(100)
for cat in ['sports', 'tech', 'geopolitics', 'weather']:
    sigs = detect_edge_signals(markets, cat)
    print(f'{cat}: {len(sigs)} signals')
    for s in sigs[:3]:
        print(f'  yes={s[\"yes_price\"]:.3f} dev={s[\"deviation\"]:.3f} {s[\"question\"][:60]}')
"
```

## Docker .env

The swarm reads from `docker/.env`, NOT the project root `.env`. Required vars:

```
POLYGONSCAN_API_KEY=...
XAI_API_KEY=...
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
POLYMARKET_PRIVATE_KEY=...   # ← commonly missing!
```

The `CLOB_PROXY_URL` is set directly in docker-compose.yml (not .env) per agent service.
Current default: `socks5://172.17.0.1:9060` (host Tor, Docker bridge IP).

## Host Tor Setup (geoblock workaround)

Docker Tor (`dperson/torproxy`) fails — ACMA blocks directory authorities from container networks.
Run Tor on the host instead:

```bash
pkill tor
tor --SocksPort 0.0.0.0:9060 --DataDirectory /tmp/tor-data &
```

Containers reach it at `socks5://172.17.0.1:9060`. Verify:
```bash
curl -s --socks5-hostname localhost:9060 https://clob.polymarket.com/time
```

Note: Tor exit nodes are blocked by Polymarket for order submission (400 `order_version_mismatch`).
For live trading, replace with a residential US SOCKS5 proxy.

## Health checks

Containers have `HEALTHCHECK --interval=300s` — status shown in `docker compose ps`.
A container that can import swarm_agent is considered healthy.
