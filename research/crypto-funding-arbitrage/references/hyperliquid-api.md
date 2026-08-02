# Hyperliquid API Reference

## Base URL
`https://api.hyperliquid.xyz/info` (POST only, JSON body)

## Key Endpoints

### metaAndAssetCtxs
```json
{"type": "metaAndAssetCtxs", "dex": ""}
```
Returns `[meta, asset_ctxs]`:
- `meta.universe[]`: `{name, szDecimals, maxLeverage, marginTableId, isDelisted?, onlyIsolated?, marginMode?}`
- `asset_ctxs[]`: `{funding, openInterest, prevDayPx, dayNtlVlm, premium, oraclePx, markPx, midPx, impactPxs[], dayBaseVlm}`

### fundingHistory
```json
{"type": "fundingHistory", "coin": "BTC", "startTime": 1700000000000, "endTime": 1700100000000}
```
Returns `[]` of `{coin, fundingRate, premium, time}` (8h intervals)

### allMids
```json
{"type": "allMids"}
```
Returns `{coin: mid_price_str}`

### perpDexs
```json
{"type": "perpDexs"}
```
Returns list of deployed perp DEXes

## Coin Naming
- Mainnet: `BTC`, `ETH`, `SOL`, `HYPE`, `SUI`, etc.
- Some have `k` prefix: `kPEPE`, `kSHIB`, `kBONK`, `kLUNC`, `kDOGS`, `kFLOKI`, `kNEIRO`
- HIP-3 dex assets: `dex:COIN` format

## Rate Limits
- No published hard limits; respect reasonable usage
- Pagination: max 500 records per time-range query

## Notes
- `oraclePx` = spot/index price
- `markPx` = mark price for PnL/liquidation
- `premium` = (mark - oracle) / oracle
- `funding` = 8h rate (decimal, e.g. g 0.0000125 = 0.00125%)
- `openInterest` = notional USD
- `dayNtlVlm` = 24h notional volume USD