# StealthTrace Scanner Patterns

Session-tested patterns from the obscure edge hunter pipeline (May 2026).

## Market Edge Detection Thresholds

When scanning Polymarket for information-asymmetry edge on low-volume markets:

```
VOLUME_MAX = 100_000      # < $100k = obscure (thin info)
VOLUME_MIN = 50           # > $50 = has activity (not dead)
EDGE_DEV_HIGH = 0.25      # price deviation from 0.50 > 25%
EDGE_DEV_MED = 0.15       # price deviation from 0.50 > 15%
EDGE_PRICE_MIN = 0.10     # ignore extreme long-shots (< 10% yes)
EDGE_PRICE_MAX = 0.90     # ignore extreme consensus (> 90% yes)
```

**Why filter price range:** Markets at 0.002 yes are almost certainly correct consensus, not mispriced edge. The sweet spot is 0.10-0.90 — prices that could genuinely be wrong due to thin information.

## Category Keywords for Polymarket

Polymarket question text patterns for automatic categorization:

```python
CATEGORIES = {
    "city_temp": ["temperature", "high temp", "low temp", "celsius", "fahrenheit"],
    "geopolitics": ["ceasefire", "russia", "ukraine", "iran", "taiwan", "tariff", "sanctions"],
    "tech_releases": ["feature", "release", "launch", "gta", "iphone", "gpt", "gemini"],
    "esports_gaming": ["map", "odd/even", "total kills", "set", "bracket", "qualify"],
    "sports_niche": ["relegat", "championship", "division", "playoff", "frame", "wickets"],
    "legal_crime": ["sentence", "prison", "verdict", "convict", "indict", "guilty"],
    "weather_climate": ["rain", "snow", "humidity", "wind", "storm", "hurricane"],
    "econ_indicators": ["fed", "interest rate", "cpi", "gdp", "wti", "crude", "gold"],
}
```

## Live Scan Results

### May 8, 2026 (500 markets)
169 obscure, 9 HIGH edge signals across sports_niche (6), esports_gaming (3).
Example: La Liga relegation (Valencia 15%, Sevilla 19%, Mallorca 14%) <$20k avg volume.

### May 9, 2026 (200 markets)
2 obscure, 2 HIGH edge — both Weinstein sentencing (categorized `other` due to missing `legal_crime` keywords in scanner). Market composition shifted toward mainstream; scan 500+ for statistically meaningful results.

**See:** [stealthscan-session-2026-05-09.md](references/stealthscan-session-2026-05-09.md)

## Polygonscan V1 Deprecation

As of May 2026, Polygonscan V1 API (`api.polygonscan.com/api`) returns:
```json
{"status":"0","message":"NOTOK","result":"deprecated V1 endpoint, switch to V2"}
```

V2 requires an API key. Free registration at polygonscan.com. Without a key, on-chain wallet tracing is blocked.
The `stealthtrace.py` scanner gracefully degrades — it runs the market layer without wallet tracing.

## DNS Bypass for Polymarket APIs

Australian ISPs (ACMA) hijack DNS for Polymarket domains. Workaround tested in production:

```bash
# Cloudflare IP for gamma-api.polymarket.com (stable)
GAMMA_IP="104.18.34.205"

curl -s --resolve "gamma-api.polymarket.com:443:$GAMMA_IP" \
  "https://gamma-api.polymarket.com/markets?limit=100" \
  -H "Host: gamma-api.polymarket.com" \
  -H "User-Agent: StealthTrace/2.1"
```

Python subprocess wrapper in `stealthscan.py` handles this automatically. No `--insecure` needed — the cert validates against the SNI hostname.
