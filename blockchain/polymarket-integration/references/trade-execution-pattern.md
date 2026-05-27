# Trade Execution UI Pattern

## Complete User Flow

1. User clicks "Trade" button on a market in MarketScanner
2. TradeModal opens with outcome selector (YES/NO), amount input, quick-select buttons
3. User selects outcome and amount, clicks "Buy YES @ $10"
4. Frontend checks USDC balance → checks allowance → approves if needed → places order
5. Transaction hash shown with Polygonscan link
6. Trade recorded in DB via POST /api/trades
7. TradeFeed and AgentConsole update automatically

## Key Contract Details

- **USDC**: `0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359` (Polygon PoS Bridge)
- **CLOB (negRiskExchange)**: `0xC5d563A36AE78145C45a50134d48A1215220f80a`
- **createOrder args**: `(marketId: uint256, outcome: uint8, price: uint256, size: uint256)`
  - outcome: 0 = NO, 1 = YES
  - price: in USDC wei (6 decimals), e.g. 0.535 → 535000
  - size: in USDC wei (6 decimals), e.g. $10 → 10000000

## USDC Approval Pattern

```typescript
const amountUSDC = BigInt(Math.round(parseFloat(amount) * 1_000_000))

// Check current allowance
const allowance = await publicClient.readContract({
  address: '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',
  abi: ['function allowance(address,address) view returns (uint256)'],
  functionName: 'allowance',
  args: [address, '0xC5d563A36AE78145C45a50134d48A1215220f80a'],
}) as bigint

// Approve if insufficient
if (allowance < amountUSDC) {
  const hash = await walletClient.writeContract({
    address: '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',
    abi: ['function approve(address,uint256) returns (bool)'],
    functionName: 'approve',
    args: ['0xC5d563A36AE78145C45a50134d48A1215220f80a', amountUSDC],
  })
  await publicClient.waitForTransactionReceipt({ hash })
}
```

## Trade Recording API

POST /api/trades
```json
{
  "marketId": "0x...",
  "side": "YES",
  "size": 10.0,
  "price": 0.535,
  "isAgentTrade": false,
  "status": "pending",
  "txHash": "0x..."
}
```

The API:
1. Finds or creates the market in DB
2. Creates a system wallet for user trades if needed
3. Records the trade
4. Updates wallet stats and agent state capital

## Error Handling

- Insufficient USDC: Show balance, suggest buying more
- Wallet rejection: Silent (user cancelled)
- Transaction failure: Show error message from contract
- Always show tx hash with Polygonscan link on success
