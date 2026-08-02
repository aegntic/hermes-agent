# Perpetual Funding Rate Mechanics

## Core Concept

Perpetual futures have no expiry. To anchor the perp price to spot, a **funding rate** is exchanged between longs and shorts every 8 hours (most exchanges).

```
If perp > spot  → funding > 0 → LONGS pay SHORTS
If perp < spot  → funding < 0 → SHORTS pay LONGS
```

## Settlement Schedule

| Exchange | Funding Interval | Payment Times (UTC) |
|----------|------------------|---------------------|
| OKX | 8 hours | 00:00, 08:00, 16:00 |
| Binance | 8 hours | 00:00, 08:00, 16:00 |
| Bybit | 8 hours | 00:00, 08:00, 16:00 |
| Hyperliquid | 1 hour | Every hour (continuous) |
| Deribit | 8 hours | 00:00, 08:00, 16:00 |

**Hyperliquid difference**: Funding accrues continuously, paid hourly. OKX/Binance/Bybit pay in discrete 8h chunks.

## Annualization

```
# OKX/Binance/Bybit (8h periods)
annualized = funding_rate_8h × 3 × 365 × 100  # % per year

# Hyperliquid (hourly)
annualized = funding_rate_1h × 24 × 365 × 100  # % per year

# Note: HL API returns 1h rate in `funding` field (metaAndAssetCtxs)
# OKX API returns 8h rate
```

## Funding Rate Components

```
funding_rate = premium_component + interest_rate_component
```

- **Premium**: `(mark_price - index_price) / index_price` — reflects basis
- **Interest rate**: Fixed per exchange (e.g., 0.01% per 8h on OKX for BTC)

## Signal Interpretation

| 8h Rate | Annualized | Market State | Signal |
|---------|------------|--------------|--------|
| > +0.05% | > +54.75% | Extreme long crowding | Contrarian short |
| +0.02% to +0.05% | +21.9% to +54.75% | Elevated long bias | Carry trade viable |
| +0.005% to +0.02% | +5.5% to +21.9% | Mild long bias | Neutral-bullish |
| -0.005% to +0.005% | -5.5% to +5.5% | Balanced | Neutral |
| -0.02% to -0.005% | -21.9% to -5.5% | Mild short bias | Neutral-bearish |
| < -0.02% | < -21.9% | Short squeeze territory | Contrarian long |

## Cash-Carry Arbitrage

**Strategy**: Long spot + Short perpetual = delta-neutral, collect funding

```
Entry:
  1. Buy spot BTC on exchange A (or USDC on A + bridge)
  2. Short BTC-PERP on exchange A (or B for cross-exchange)
  
PnL = Σ(funding_rate_i × position_size)  per funding period
```

**Risks**:
- Funding flips negative → carry becomes cost
- Basis risk: perp-spot basis widens → mark-to-market loss on short
- Liquidation risk: use 3-5x max leverage
- Exchange risk: counterparty, downtime, withdrawal limits
- Execution slippage on entry/exit

## Cross-Exchange Funding Arb

Different exchanges → different funding rates for same asset.

```
Example:
  OKX:    +0.010% (8h)  → +10.95% annualized
  Binance: +0.025% (8h) → +27.38% annualized
  
Strategy:
  Short Binance perp + Long OKX spot (or OKX perp hedged)
  Net carry = 0.025% - 0.010% = 0.015% per 8h = 16.4% annualized
```

## Basis vs Funding

| Metric | What It Shows |
|--------|---------------|
| **Spot-Perp Basis** | Current price difference (instantaneous) |
| **Funding Rate** | Cost to hold perp position (forward-looking) |
| **Annualized Basis** | Quarterly future basis annualized (term structure) |
| **Funding Premium** | Component of funding from mark-index difference |

## Historical Patterns (BTC)

- Funding > +0.05% for 3+ periods → 70% prob of 5-10% correction within 7 days
- Funding < -0.03% for 3+ periods → 65% prob of 5-15% bounce within 7 days
- These are **contrarian** signals — extremes = crowded positioning

## OI × Funding Matrix

| OI Change 24h | Funding | Signal |
|---------------|---------|--------|
| > +5% | > +0.03% | Leveraged long buildup (squeeze risk) |
| > +5% | < -0.01% | Leveraged short buildup (short squeeze) |
| < -5% | > 0 | Long liquidation (forced closing) |
| < -5% | < 0 | Short liquidation (forced closing) |
| ±2% | ±0.005% | Quiet market (low conviction) |