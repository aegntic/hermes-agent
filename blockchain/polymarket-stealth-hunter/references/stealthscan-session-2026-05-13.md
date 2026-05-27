# StealthScan Session — 2026-05-13

## Run Parameters
- Script: `stealthscan.py` (no Polygonscan key, market-only mode)
- Markets fetched: 200 (Gamma API, default sort)
- Filters applied: volume $50–$100k, deviation > 0.30 from 0.50
- Wallet tracing: not run (no POLYGONSCAN_API_KEY)

## Results

### Obscure Markets Found: 2
Both are the Weinstein sentencing pair — same event cluster:

| Market | Volume | Yes Price | Deviation | Signal |
|--------|--------|-----------|-----------|--------|
| Sentenced to >30 years | $65,316 | 0.074 | 0.426 | HIGH |
| Sentenced to 5–10 years | $72,100 | 0.080 | 0.436 | HIGH |

### Why Only 2 Markets
- Gamma API default sort returns higher-volume/active markets first
- 200-market fetch is shallow; 500+ needed for full obscure coverage
- All other markets either had volume >$100k (mainstream) or <$50 (dead)

### Category Breakdown
- `other`: 2 markets (both Weinstein)
- All predefined categories (sports_niche, geopolitics, tech, etc.): **0 matches**

## Critical Finding: Filter Drift

Both flagged markets have yes prices at 0.074–0.080, which is **below the documented
price range filter of 0.10–0.90**. The code does NOT implement this filter, so extreme
long-shots leak through as false HIGH signals.

**Action needed**: Add price range gate to `stealthscan.py` scan() function:
```python
if yes < 0.10 or yes > 0.90:
    continue
```
This would have excluded both Weinstein markets and produced a **CLEAN SCAN** result,
which is the correct signal for this dataset.

## Comparison: May 8 vs May 13

| Metric | May 8 (500 markets) | May 13 (200 markets) |
|--------|--------------------|--------------------|
| Obscure found | 169 | 2 |
| After price filter | 9 HIGH | 0 HIGH |
| Top category | sports_niche | other (Weinstein) |

The May 8 scan with 500 markets and proper category keywords found meaningful signals.
The May 13 thin scan with 200 markets found nothing actionable — mostly due to shallow
pagination and the missing price filter.

## Recommended Fix
1. Add 0.10–0.90 price range filter to stealthscan.py
2. Increase market fetch to 500+ with pagination
3. Re-run to establish clean baseline before tuning thresholds further