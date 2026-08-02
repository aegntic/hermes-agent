---
name: crypto-funding-arbitrage
version: 0.1.0
description: Cross-exchange perpetual futures funding rate arbitrage analysis — Hyperliquid, OKX, Binance, Bybit. Funding rate comparison, cash-carry trade construction, liquidation heatmap estimation, and actionable trade setup generation.
category: research
tags: [crypto, perpetuals, funding-rates, arbitrage, hyperliquid, okx, quantitative]
---

# Crypto Perpetual Funding Arbitrage Analysis

## Overview

Systematic framework for identifying and executing funding rate arbitrage opportunities across crypto perpetual futures exchanges. Covers Hyperliquid (on-chain CLOB), OKX, Binance, and Bybit (CEX).

## Core Methodology

### 1. Data Collection

**Hyperliquid API** (`https://api.hyperliquid.xyz/info`):
- `metaAndAssetCtxs` — universe metadata + asset contexts (markPx, funding, openInterest, premium, oraclePx)
- `fundingHistory` — historical funding rates per coin (8h intervals)
- `allMids` — current mid prices for all coins

**OKX API** (`https://www.okx.com/api/v5`):
- `/public/funding-rate` — current 8h funding rate
- `/public/funding-rate-history` — historical funding rates
- `/public/open-interest` — open interest in contracts and USD
- `/market/ticker` — spot prices for basis calculation

### 2. Funding Rate Regime Classification

```python
def funding_regime(rates_7d: List[float]) -> str:
    avg = np.mean(rates_7d)
    recent = rates_7d[-3:]
    consecutive_pos = all(r > 0 for r in recent)
    consecutive_neg = all(r < 0 for r in recent)
    
    if avg > 0.0003 and consecutive_pos: return "overheated_long"
    elif avg > 0.0001 and consecutive_pos: return "bullish_carry"
    elif avg < -0.0002 and consecutive_neg: return "overheated_short"
    elif avg < -0.00005 and consecutive_neg: return "bearish_carry"
    else: return "neutral"
```

### 3. Cross-Exchange Arbitrage Signal

| Spread (Annualized) | Action |
|---------------------|--------|
| > 30% | High conviction — size aggressively |
| 15-30% | Strong — standard position |
| 5-15% | Marginal — small position / wait for widening |
| < 5% | No trade |

**Direction logic**: Short the exchange with higher funding, long spot on the exchange with lower funding (or hedge with opposite perp).

### 4. Cash-Carry Trade Construction

```python
def carry_trade(funding_8h: float, spot: float, perp: float, notional: float = 100_000):
    if funding_8h <= 0: return {"viable": False}
    annualized = funding_8h * 3 * 365 * 100
    monthly_usd = funding_8h * 3 * 30 * notional
    basis_pct = (perp - spot) / spot * 100
    return {"annualized_pct": annualized, "monthly_usd": monthly_usd, "basis_pct": basis_pct, "viable": annualized > 10}
```

### 5. Liquidation Heatmap Estimation

From open interest and max leverage tiers, estimate liquidation clusters:

```python
def estimate_clusters(coin: str, mark: float, oi: float, max_lev: int):
    # Distribute OI across leverage buckets: 5x(25%), 10x(35%), 20x(25%), max_lev(15%)
    # Long liq = mark * (1 - 1/lev + 0.005)
    # Short liq = mark * (1 + 1/lev - 0.005)
    # Track distance_pct and oi_at_risk per cluster
```

## Trade Setup Template

Each actionable setup includes:
- **Name**: `{COIN} {Strategy} ({Exchange(s)})`
- **Type**: `delta_neutral_carry` | `funding_arb` | `liq_cascade` | `short_squeeze`
- **Entry**: Exact leg construction
- **Funding**: Current rates on each exchange
- **Annualized Yield**: Projected
- **Monthly USD (100k notional)**: Cash flow estimate
- **Risk**: Key risks (funding flip, execution, exchange downtime)
- **Exit**: Specific trigger conditions

## Risk Parameters

| Parameter | Default | Rationale |
|-----------|---------|-----------|
| Max leverage (carry) | 3-5x | Avoid liquidation on basis widening |
| Max single-coin allocation | 30% | Diversification |
| Stop loss (floating) | 3-month expected carry | Cut if drawdown exceeds projected profit |
| Min margin ratio | 50% | Buffer from liquidation |
| Exit spread threshold | 2% annualized | Close when arb compresses |

## Quick Start

```bash
# Run the scanner
python3 scripts/funding_arbitrage_scan.py

# Or import in Python
from scripts.funding_arbitrage_scan import main
main()
```

## References

- [Hyperliquid API](references/hyperliquid-api.md)
- [OKX API](references/okx-api.md)
- [Funding Rate Mechanics](references/funding-mechanics.md)

## Scripts

- `scripts/funding_arbitrage_scan.py` — Full cross-exchange scanner with trade setup generation