# Polymarket API DNS Bypass — Working Technique

## Problem

Some ISPs (notably Australian ISPs via ACMA) DNS-hijack Polymarket domains, returning fake IPs or blocking entirely. Standard workarounds fail:

- `requests.get(url, verify=False)` — Cloudflare rejects TLS handshake without proper SNI
- `axios + https.Agent({ rejectUnauthorized: false })` — same TLS rejection
- Plain `fetch()` — DNS resolves to blocked IP

## Working Solution: curl --resolve

Use curl with `--resolve` to bypass DNS entirely, connecting directly to Cloudflare's edge IP with the correct `Host` header:

```bash
GAMMA_IP="104.18.34.205"  # Resolve with: dig +short gamma-api.polymarket.com @1.1.1.1

curl -s --resolve "gamma-api.polymarket.com:443:$GAMMA_IP" \
  "https://gamma-api.polymarket.com/markets?limit=100" \
  -H "Host: gamma-api.polymarket.com" \
  -H "User-Agent: YourApp/1.0"
```

### Why This Works

1. `--resolve` forces curl to connect to the specified IP regardless of DNS
2. The `Host` header matches what Cloudflare expects for SNI
3. Cloudflare's edge accepts the connection because the TLS SNI matches the Host header
4. This is a pure TCP+TLS level workaround — no SSL verification bypass needed

## Python Implementation

If `requests` library is needed (for session management, auth, etc.), use `subprocess` + curl:

```python
import subprocess, json

def polymarket_get(path: str) -> dict:
    """Fetch Polymarket API via curl DNS bypass."""
    result = subprocess.run([
        "curl", "-s",
        "--resolve", f"gamma-api.polymarket.com:443:104.18.34.205",
        f"https://gamma-api.polymarket.com{path}",
        "-H", "Host: gamma-api.polymarket.com",
        "-H", "User-Agent: YourApp/1.0",
        "--max-time", "15",
    ], capture_output=True, text=True, timeout=20)
    return json.loads(result.stdout)
```

`requests` library with `verify=False` will NOT work — Cloudflare's edge requires valid SNI, and `verify=False` only skips cert validation, not SNI matching. The raw socket approach with curl is the only reliable method.

## IP Refresh

Cloudflare rotates edge IPs periodically. Refresh with:
```bash
dig +short gamma-api.polymarket.com @1.1.1.1
```

Cache the result to avoid repeated DNS queries (Cloudflare may rate-limit).

## Polymarket Data Format Quirks

### outcomePrices is a JSON string, not an array

```python
# WRONG:
prices = market["outcomePrices"]  # Returns '["0.545", "0.455"]' (string!)

# CORRECT:
import json
prices = market["outcomePrices"]
if isinstance(prices, str):
    prices = json.loads(prices)
yes_price = float(prices[0])
```

### Volume has multiple granularities

The Gamma API returns both total and time-windowed volume:
- `volume` / `volumeNum` / `volumeClob` — total all-time volume
- `volume24hr` / `volume24hrClob` — last 24 hours
- `volume1wk` / `volume1wkClob` — last week
- `volume1mo` / `volume1moClob` — last month

For obscure market detection, use total volume. For recency signals, use 24h or 1wk.

### Leaderboard doesn't expose wallet addresses

The `/v1/leaderboard` endpoint returns `user: ""` — wallet addresses are anonymized. To get real addresses, use:
- Polygonscan (trace CTF/CLOB contract interactions)
- CLOB API trade history
- On-chain event logs from Polymarket contracts
