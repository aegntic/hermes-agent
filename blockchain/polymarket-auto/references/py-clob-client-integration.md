# py-clob-client Integration Pattern

The official Polymarket Python SDK replaces the broken direct-contract ABI in trade_executor.py.

## Client Setup

```python
from py_clob_client.client import ClobClient
from py_clob_client.constants import POLYGON

client = ClobClient(
    host="https://clob.polymarket.com",  # or proxy URL for geoblock bypass
    key=private_key,
    chain_id=POLYGON,
    signature_type=0,  # 0=EOA, 1=Polymarket proxy
    funder=wallet_address,
)
# Use create_or_derive (not derive_api_key alone — fails for new wallets)
client.set_api_creds(client.create_or_derive_api_creds())
```

## Order Lifecycle

```python
from py_clob_client.clob_types import OrderArgs
from py_clob_client.order_builder.constants import BUY

# 1. Get market → resolve token IDs
market = client.get_market(condition_id="0x...")
yes_token = next(t for t in market["tokens"] if t["outcome"] == "Yes")
no_token = next(t for t in market["tokens"] if t["outcome"] == "No")

# 2. Create order args
order_args = OrderArgs(
    price=0.55,       # price per share (0.01-0.99)
    size=100,         # number of shares
    side=BUY,         # BUY or SELL
    token_id=yes_token["token_id"],
)

# 3. Sign + submit
signed = client.create_order(order_args)
resp = client.post_order(signed)  # Returns dict with orderID, transactionHash
```

## Critical Quirks

- **`derive_api_key()` fails for fresh wallets**: The wallet must have interacted with Polymarket at least once OR use `create_or_derive_api_creds()` which falls back to `create_api_key()`.
- **Token IDs**: YES and NO outcomes each have a unique `token_id` string (not the CTF condition ID).
- **Price/Size**: `price` is per-share (0.01-0.99), `size` is share count, NOT USDC amount. Convert: `size_shares = int(size_usdc / price)`.
- **Minimums**: Clamp price ≥ 0.01, size ≥ 1 share.
- **Signature type 0**: EOA wallet mode works without a Polymarket proxy wallet. No manual trade needed.
- **Cache market data**: `get_market()` is a network call; cache results per condition_id to avoid redundant requests.

## Package Version

```txt
py-clob-client==0.34.6  # Latest as of 2026-05
socksio==1.0.0          # Required for SOCKS5 proxy support in httpx
```

## CLOB Contract Reality

The CLOB contract (`0xC5d563A36AE78145C45a50134d48A1215220f80a`) does NOT have `createOrder`. Orders are created OFF-CHAIN, signed with EIP-712, and submitted via REST API. On-chain functions are for settlement only:

- `fillOrder(Order, uint256)` — fill existing maker order
- `matchOrders(Order, Order[], uint256, uint256[])` — match as taker
- `cancelOrder(Order)` — cancel
- `registerToken(uint256, uint256, bytes32)` — register CTF token

The fabricated ABI in the original `docker/trade_executor.py` (with `createOrder(marketId, outcome, price, size)`) does not match any real contract function.
