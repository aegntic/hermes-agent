# Polymarket DNS Bypass (May 2026)

Some ISPs (notably Australian ACMA-mandated blocks) resolve Polymarket domains
to `blocked.broadband.net.au` or similar. Bypass by resolving the IP directly
and setting the Host header.

## Working IPs

- `104.18.33.93` — Cloudflare edge (may rotate)
- `104.18.34.205` — alternate Cloudflare edge

## Curl Method (most reliable)

```bash
GAMMA_IP="104.18.34.205"
HOST="gamma-api.polymarket.com"

curl -s --resolve "${HOST}:443:${GAMMA_IP}" \
  "https://${HOST}/markets?limit=100" \
  -H "Host: ${HOST}" \
  -H "User-Agent: StealthTrace/2.1" \
  --max-time 15
```

## Python Requests Method (fails on some Cloudflare configurations)

```python
# May fail with SSL handshake errors due to Cloudflare's SNI requirements
session = requests.Session()
session.headers["Host"] = "gamma-api.polymarket.com"
resp = session.get(f"https://{GAMMA_IP}/markets?limit=100", verify=False)
```

Prefer subprocess + curl for reliability. Use `verify=False` with urllib3 warnings
disabled when using requests.

## Endpoints

| API | Host | Notes |
|-----|------|-------|
| Gamma Markets | gamma-api.polymarket.com | Market data, events, volume |
| Data API | data-api.polymarket.com | Trades, leaderboard, user data |
| CLOB | clob.polymarket.com | Orderbook, orders |
