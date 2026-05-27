# Polygonscan API V2 Migration (May 2026)

## The Problem

All V1 endpoints at `api.polygonscan.com/api` return:
```
{"status":"0","message":"NOTOK","result":"You are using a deprecated V1 endpoint, switch to Etherscan API V2 using https://docs.etherscan.io/v2-migration"}
```

This happens even with a valid API key. The V2 path `api.polygonscan.com/v2/api` returns 404 — it's not deployed yet.

## The Fix

Use the Etherscan V2 API with `chainid=137` for Polygon:

```python
# OLD (broken):
url = "https://api.polygonscan.com/api?module=account&action=txlist&address=0x..."

# NEW (working):
url = "https://api.etherscan.io/v2/api?chainid=137&module=account&action=txlist&address=0x..."
```

## Required Changes

1. Base URL: `https://api.etherscan.io/v2/api` (not api.polygonscan.com)
2. Every request MUST include `chainid=137` parameter
3. API key still goes in `apikey=` parameter
4. Response format is identical to V1 — same JSON structure, same fields

## Token Transfers (USDC)

For ERC-20 token transfers (tokentx), same pattern:
```
https://api.etherscan.io/v2/api?chainid=137&module=account&action=tokentx&contractaddress=0x2791...&address=0xWHALE&page=1&offset=100&sort=desc&apikey=KEY
```

## Rate Limits

Free tier: 5 calls/sec with API key. Without key: same endpoints don't work at all.
Paid tiers available at etherscan.io.

## Fallback: Direct Polygon RPC

When Polygonscan is unavailable, use `eth_getLogs` via public Polygon RPC for USDC Transfer events:
- Topic: `0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef` (keccak of Transfer(address,address,uint256))
- Address: USDC contract `0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174`
- Working RPCs: `https://polygon-bor-rpc.publicnode.com`, `https://1rpc.io/matic`
