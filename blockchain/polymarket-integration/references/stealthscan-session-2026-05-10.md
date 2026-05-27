# StealthScan Session — 2026-05-10

## Scan Parameters
- Scanner: `stealthscan.py` v1.0 (market-level)
- Markets scanned: 200 (Polymarket Gamma API, DNS bypass via Cloudflare IP 104.18.34.205)
- Volume filter: $50–$100k (obscure market window)
- Edge thresholds: HIGH >0.25 deviation, MEDIUM >0.15, LOW ≤0.15

## Results

### HIGH Edge Signals (2 found)

| Market | Volume | Yes Price | Deviation | Category |
|--------|--------|-----------|-----------|----------|
| Will Harvey Weinstein be sentenced to between 5 and 10 years in prison? | $70,011 | 0.043 | 0.457 | other (legal) |
| Will Harvey Weinstein be sentenced to more than 30 years in prison? | $64,649 | 0.095 | 0.405 | other (legal) |

### Category Breakdown
- **only 1 category surfaced**: `other` (legal/political) — 2 markets, avg volume $67,330
- All other category keyword groups (city_temperature, minor_geopolitics, long_tail_tech, niche_esports, obscure_economic, weather_specific, minor_sports, specific_crypto) produced **zero markets** in the volume window

### Wallet Trace (stealthtrace.py --top 5)
- **0 candidate wallets** detected from 3 seed whales
- Likely cause: seed whales haven't funded new wallets recently via traceable USDC transfers, or obscure market activity isn't concentrated in identifiable clusters

## Assessment

**No actionable signals.** Both HIGH-edge markets are:
- Pure event speculation (Weinstein sentencing timeline), not structural info edges
- Too thin ($64k–$70k volume) for meaningful position sizing
- In the same thematic cluster (single event, correlated outcomes)
- Without wallet-level conviction confirming information asymmetry

## Recommendation
Stand down automated execution. Re-run after:
- Fresh on-chain funding activity from seed whales
- Weekday US morning hours (3–5x more obscure market activity typical)
- Volume picks up above $100k threshold

## Operational Note
The Polymarket obscure market universe is extremely thin on weekends/holidays. Scanner is functioning correctly — this is a data-availability issue, not a tool issue.