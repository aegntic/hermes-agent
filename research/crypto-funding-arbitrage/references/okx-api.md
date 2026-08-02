# OKX API Reference (Public Market Data)

## Base URL
`https://www.okx.com/api/v5`

## Endpoints

### Funding Rate (Current)
```
GET /public/funding-rate?instId=BTC-USDT-SWAP
```
Response: `{code, msg, data: [{instId, fundingRate, nextFundingTime, fundingTime}]}`
- `fundingRate`: 8h rate as decimal string (e.g. "0.000047")

### Funding Rate History
```
GET /public/funding-rate-history?instId=BTC-USDT-SWAP&before=1700000000000&after=1699900000000&limit=100
```
Response: `{code, msg, data: [{instId, fundingRate, fundingTime}]}`

### Open Interest
```
GET /public/open-interest?instId=BTC-USDT-SWAP&instType=SWAP
```
Response: `{code, msg, data: [{instId, oi, oiCcy, ts}]}`
- `oi`: contracts
- `oiCcy`: USD notional

### Spot Ticker
```
GET /market/ticker?instId=BTC-USDT
```
Response: `{code, msg, data: [{instId, last, askPx, bidPx, open24h, high24h, low24h, volCcy24h, vol24h, ts}]}`

### Batch Tickers
```
GET /market/tickers?instType=SPOT
```

### Candlesticks
```
GET /market/candles?instId=BTC-USDT&bar=1H&limit=100
```

## Instrument IDs
- Spot: `BTC-USDT`, `ETH-USDT`
- Perpetual: `BTC-USDT-SWAP`, `ETH-USDT-SWAP`
- Quarterly: `BTC-USDT-250328` (YYMMDD)

## Rate Limits
- Public endpoints: 20 req/s per IP
- No auth needed for market data

## Notes
- All timestamps in milliseconds
- `code: "0"` = success
- Funding paid at 00:00, 08:00, 16:00 UTC
- OKX funding rate is per 8h period