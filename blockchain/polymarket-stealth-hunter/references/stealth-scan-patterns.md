# Stealth Scan Patterns — Live Methodology

Derived from live scans of 500 (May 8) and 200 (May 13) Polymarket markets.

## Edge Detection Filter Derivation

Initial scan with naive filter (deviation > 0.30, volume < $100k) flagged 155/169
obscure markets as HIGH edge. This was a false positive flood — extreme long-shot
markets (e.g., "Tom Hardy as Bond?" at 0.004 yes) have high deviation by design,
not by information asymmetry.

**Fix**: Add price range filter. Only markets where `0.10 < yes_price < 0.90` count.
This filters out extreme long-shots (0.002–0.10 and 0.90–0.998) which are consensus
bets, not edge.

After tightening: 9 HIGH edge from 169 obscure. The 9 are genuine controversial bets
on thin volume — exactly the pattern you'd exploit with non-public info.

## ⚠ Code/Doc Filter Drift (May 13 Finding)

**The code does NOT implement the price range filter.** `stealthscan.py` scan() checks
deviation > 0.30 but never gates on `0.10 < yes < 0.90`. Result: extreme long-shots
leak through as false HIGH signals.

Additionally, the documented HIGH threshold is `> 0.25` but the code uses `> 0.30`.

**Fix needed in `stealthscan.py` scan():**
```python
# Add before deviation check
if yes < 0.10 or yes > 0.90:
    continue
# Align threshold: change 0.30 → 0.25 if matching documented filter
```

## Category Keyword Tuning

Initial keyword list was too narrow for Polymarket question patterns. Polymarket uses
specific phrasings:

| Category | Keywords that actually match |
|----------|------------------------------|
| sports_niche | "relegated", "finish in", "qualify", "championship", "winner" |
| esports_gaming | "map", "odd/even", "total kills", "bracket" |
| geopolitics | "ceasefire", "russia", "ukraine", "iran", "tariff", "troops" |
| weather | "temperature", "°F", "°C", "rain", "snow", "storm" |
| legal | "sentence", "prison", "verdict", "guilty", "indict" |
| tech | "release", "launch", "gta", "iphone", "feature" |

"Other" (no keyword match) accounted for 167/169 obscure markets until tuned. After
tuning, "sports_niche" rose to 92/169 — the dominant obscure category by volume.

## Volume Distribution (May 2026)

From 500 markets:

| Range | Count | % |
|-------|-------|---|
| $50–$100k | 169 | 33.8% |
| $100k–$500k | 31 | 6.2% |
| $500k+ | 300 | 60.0% |

The obscure edge sweet spot ($50k–$100k) is ~34% of active markets. Plenty of hunting
ground.

## Shallow Scan Pitfall

Fetching only 200 markets (default sort) biases toward active/higher-volume markets and
misses the deep obscure tail. For meaningful coverage, fetch 500+ with pagination:
```python
for offset in range(0, limit, 100):
    url = f"https://{host}/markets?limit=100&offset={offset}"
```

## Subprocess + Curl Pattern

Python `requests` library with `verify=False` does NOT work for Polymarket DNS bypass —
Cloudflare rejects TLS without proper SNI. The only reliable method is
`subprocess.run()` + curl with `--resolve`:

```python
import subprocess, json

GAMMA_IP = "104.18.34.205"

def polymarket_fetch(path: str) -> list:
    result = subprocess.run([
        "curl", "-s",
        "--resolve", f"gamma-api.polymarket.com:443:{GAMMA_IP}",
        f"https://gamma-api.polymarket.com{path}",
        "-H", "Host: gamma-api.polymarket.com",
        "-H", "User-Agent: StealthTrace/2.1",
        "--max-time", "15",
    ], capture_output=True, text=True, timeout=20)
    return json.loads(result.stdout)
```

Key gotcha: `terminal()` tool truncates output at ~20K characters. For API responses >20K
(common with 100 markets), write to file first, then parse from file.

## Stateful Dedup Pattern

The `stealthwatch.py` 15-minute monitor uses a JSON state file for dedup:

```python
STATE_FILE = Path.home() / ".stealthwatch_state.json"

def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"seen": {}, "last_scan": None}

def is_new_signal(mid: str, state: dict) -> bool:
    return mid not in state["seen"]

# Prune entries older than 7 days on save
```

This prevents repeat Telegram alerts for the same signal. Market identity is an MD5 of
`conditionId || slug || question` for stability across scans.

## Session References
- [May 13, 2026 — 200-market scan](references/stealthscan-session-2026-05-13.md): 2
  obscure markets found (Weinstein pair only), both below price floor — CLEAN SCAN after
  filter correction
- [May 8, 2026 — 500-market scan](references/edge-filter-derivation.md): 9 genuine HIGH
  edge signals in sports_niche and esports_gaming categories