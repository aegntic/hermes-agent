# CLOB Contract Analysis (Polygon: 0xC5d563A3...)

## What the old code assumed

`docker/trade_executor.py` (v1) had this fabricated ABI:

```python
CLOB_ABI = json.loads('[{"inputs":[{"internalType":"uint256","name":"marketId"...}],"name":"createOrder"...}]')
```

It assumed a simple `createOrder(marketId, outcome, price, size)` function that takes a CTF condition ID and submits an order directly on-chain. **This function does not exist.**

## What's actually on-chain

Fetched from Polygonscan V2 API. The real functions at `0xC5d563A36AE78145C45a50134d48A1215220f80a`:

| Function | Signature | Purpose |
|----------|-----------|---------|
| `fillOrder` | `(Order order, uint256 fillAmount)` | Fill an existing signed order |
| `matchOrders` | `(Order takerOrder, Order[] makerOrders, uint256 takerFillAmount, uint256[] makerFillAmounts)` | Match as taker against maker orders |
| `cancelOrder` | `(Order order)` | Cancel own order |
| `cancelOrders` | `(Order[] orders)` | Batch cancel |
| `registerToken` | `(uint256 token, uint256 complement, bytes32 conditionId)` | Register CTF token pair |
| `getConditionId` | `(uint256 token)` | Reverse lookup token → conditionId |
| `validateOrder` | `(Order order)` | Validate order signature |
| `hashOrder` | `(Order order)` | EIP-712 hash |
| `domainSeparator` | `()` | EIP-712 domain separator |
| `incrementNonce` | `()` | Increment maker nonce |
| `getOrderStatus` | `(bytes32 orderHash)` | Check if filled/cancelled |
| `pauseTrading` / `unpauseTrading` | `()` | Circuit breaker |

## Order struct

```solidity
struct Order {
    uint256 salt;
    address maker;
    address signer;
    address taker;       // address(0) = anyone can fill
    uint256 tokenId;     // ERC1155 CTF token ID (NOT condition ID)
    uint256 makerAmount;
    uint256 takerAmount;
    uint256 expiration;
    uint256 nonce;
    uint256 feeRateBps;
    uint8 side;          // 0=BUY, 1=SELL
    uint8 signatureType; // 0=EOA, 1=PolyProxy, 2=GnosisSafe
    bytes signature;
}
```

## Key Insights

1. **tokenId ≠ conditionId** — Each YES/NO outcome is a separate ERC1155 token with its own ID. The condition ID is a separate hash stored via `registerToken`.

2. **Orders are created off-chain** — Signed with EIP-712, then submitted to the REST API or filled on-chain. There is no on-chain order creation.

3. **The old code was silently reverting** — Calling `createOrder()` on the CLOB hit a function selector with no match, consumed 23k gas, and reverted with no error message (fallback function behavior).

4. **REST API is the correct path** — `py-clob-client` handles EIP-712 signing and REST API submission. Direct contract calls are only for advanced use cases (matching, filling, canceling existing orders).

## Verification

```bash
# Get contract ABI from Polygonscan
curl -s "https://api.etherscan.io/v2/api?chainid=137&module=contract&action=getabi&address=0xC5d563A36AE78145C45a50134d48A1215220f80a&apikey=NXRHAF3I29C599YA5GVT52DIIJCK5AUXNV" | python3 -c "import json,sys; d=json.load(sys.stdin); abi=json.loads(d['result']); [print(f['name']) for f in abi if f.get('type')=='function' and 'order' in f.get('name','').lower()]"
```
