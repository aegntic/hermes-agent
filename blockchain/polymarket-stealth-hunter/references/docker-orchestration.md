# Docker Multi-Agent Orchestration

Architecture for running parallel StealthTrace scanner instances with network isolation.

## docker-compose.yml

Four agent instances (sports, geopolitics, tech, weather) + orchestrator:

```yaml
services:
  sports:
    build: .
    restart: unless-stopped
    environment:
      STEALTH_CATEGORY: sports
      POLYGONSCAN_API_KEY: "${POLYGONSCAN_API_KEY:-}"
      XAI_API_KEY: "${XAI_API_KEY:-}"
    volumes:
      - stealth_db:/app/data

  orchestrator:
    build:
      dockerfile: Dockerfile.orchestrator
    ports:
      - "9090:9090"   # Prometheus metrics
      - "9091:9091"   # Kill-switch API
    volumes:
      - stealth_db:/app/data

volumes:
  stealth_db:
```

Key design decisions:
- Each agent gets `STEALTH_CATEGORY` env var to filter its market scan
- Shared `stealth_db` volume for cross-instance cluster detection
- Staggered startup (5s gaps) to avoid API rate limit pileup
- VPN sidecar placeholders per instance (replace with real proxy config)

## Orchestrator Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `:9090/metrics` | GET | Prometheus text format |
| `:9090/health` | GET | Health check |
| `:9091/status` | GET | Agent status + cluster alerts |
| `:9091/killswitch` | POST | Emergency stop all agents |

## Cluster Detection

Cross-instance detection queries shared SQLite:

```sql
SELECT category, COUNT(DISTINCT instance) as instances
FROM signals
WHERE first_seen > datetime('now', '-24 hours')
GROUP BY category
HAVING instances >= 2
```

When 2+ instances detect HIGH signals in the same category within 24h, a cluster alert fires. This is the LAYER 5 signal — multiple isolated scanners converging on the same obscure category.

## Staggered Start Script

```bash
docker compose up -d sports; sleep 5
docker compose up -d geopolitics; sleep 5
docker compose up -d tech; sleep 5
docker compose up -d weather; sleep 3
docker compose up -d orchestrator
```

Without staggering, all 4 instances hit Polygonscan/Polymarket simultaneously → rate limit. 5s gaps ensure no two instances share the same API call window.

## VPN Integration

Each agent has a `network_mode: "service:vpn-<category>"` slot for proxy isolation. Replace the Alpine placeholder with:
- `gluetun` (WireGuard/OpenVPN Docker image)
- SOCKS5 proxy sidecar
- Dedicated network namespace with `ip netns`

Without VPN isolation, all instances share the same outbound IP — the Polymarket API could fingerprint them as a single operator.
