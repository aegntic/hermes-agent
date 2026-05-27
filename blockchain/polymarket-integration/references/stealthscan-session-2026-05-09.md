# StealthScan Live Session — 2026-05-09

200 markets scanned via curl DNS bypass (gamma-api.polymarket.com, IP 104.18.34.205).

## Results

- **200 markets** fetched (2 batches of 100)
- **2 obscure markets** found (< $100k volume, > $50)
- **2 HIGH edge signals**, 0 MEDIUM

## HIGH Edge Signals

| Market | Volume | YES Price | Deviation |
|--------|--------|-----------|-----------|
| Will Harvey Weinstein be sentenced to between 5 and 10 years in prison? | $69,502 | 0.054 | 0.446 |
| Will Harvey Weinstein be sentenced to more than 30 years in prison? | $64,339 | 0.162 | 0.338 |

Both categorized as `other` — the `legal_crime` category was missing from the scanner's keyword list.

## Key Findings

### 1. Missing Category Keyword: `legal_crime`
The `CATEGORY_KEYWORDS` dict in `stealthscan.py` lacks legal/crime terms despite `references/stealth-scan-patterns.md` already defining a `legal_crime` category. The Weinstein sentencing markets fell through to `other`. Fix: add `"legal_crime": ["sentence", "prison", "verdict", "convict", "indict", "guilty", "sentencing", "incarceration", "jail"]`.

### 2. Threshold Mismatch: HIGH Edge = 0.30 in Source vs 0.25 in Docs
- `stealthscan.py` line 145: `if dev > 0.30` → HIGH
- `references/stealth-scan-patterns.md` documents `>0.25` as HIGH
- `polymarket-stealth-hunter` SKILL.md also documents `>0.25`
- **The docs are correct; the source code uses a stricter threshold.** Fix: change `0.30` → `0.25` in stealthscan.py to match documented behavior and catch more signals.

### 3. Volume Sample Drastic Reduction
- May 8, 2026 (500 markets): 169 obscure, 9 HIGH edge
- May 9, 2026 (200 markets): 2 obscure, 2 HIGH edge
- Market conditions shifted heavily toward high-volume mainstream markets. The 200-market sample is too small for reliable category distribution — scan 500+ for statistically meaningful results.

### 4. DNS Bypass Confirmed Working
- `curl --resolve` with IP `104.18.34.205` returned valid data
- No API errors, no Cloudflare blocks
- IP is still current as of May 9, 2026

## Recommendations

1. Add `legal_crime` keywords to `stealthscan.py` CATEGORY_KEYWORDS
2. Fix HIGH threshold: `0.30` → `0.25` in stealthscan.py
3. Default scan to 500 markets for statistical reliability
4. Run full stealthtrace.py (with Polygonscan key) to trace wallet funding for these 2 Weinstein markets