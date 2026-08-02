# StealthScan Filter Drift Fix — 2026-07-02

## Problem

`stealthscan.py` had drifted from its documented behavior, producing false HIGH signals.

- Missing price gate: extreme long-shots (yes price < 0.10 or > 0.90) were not excluded.
- Threshold mismatch: code used `dev > 0.30` for HIGH; docs specified `> 0.25`.
- Missing `legal_crime` category caused sentencing/prison markets to fall into `other`.

## Reproduction (before fix)

```bash
cd ~/AE/01_Laboratory/polymarket-auto
python3 stealthscan.py
```

Output showed 11 HIGH signals, including markets priced at 0.001 that are extreme
long-shots, not genuine edge.

## Fix Applied

```python
# CATEGORY_KEYWORDS addition
"legal_crime": [
    "sentence", "prison", "verdict", "convict", "indict", "guilty",
    "sentencing", "incarceration", "jail"
],

# In scan() before deviation check
if yes < 0.10 or yes > 0.90:
    continue

# Align HIGH threshold
if dev > 0.25:
    signal = "HIGH"
```

## Result

After fix:
- 200 markets loaded
- 4 obscure markets found
- 1 HIGH, 2 MEDIUM, 1 LOW

Single HIGH signal: `Will Haley Stevens win the 2026 Michigan Democratic Primary?`
at yes price 0.135, volume $63,889, deviation 0.365.

## Verification

```bash
python3 -m py_compile stealthscan.py   # syntax OK
python3 stealthscan.py                # runs and returns expected output
```

Project lint (`bun run lint`) is not configured for Python and fails on unrelated
TypeScript files; do not use it to validate `stealthscan.py`.
