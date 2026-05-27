# wagmi v2 → v3 Migration: useBalance API Changes

## The Change

wagmi v3 changed the `useBalance` hook API:

### v2 (old)
```typescript
const { data } = useBalance({
  address,
  token: '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',
  chainId: 137,
})
// data.formatted → '100.50'
```

### v3 (new)
```typescript
const { data } = useBalance({
  address,
  contract: '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359' as `0x${string}`,
  chainId: 137,
})
// data.value → 100500000n (bigint, 6 decimals for USDC)
// data.decimals → 6
// data.symbol → 'USDC'
```

## Balance Conversion

```typescript
const balance = data
  ? parseFloat(data.value.toString()) / Math.pow(10, data.decimals)
  : 0
```

## Files to Check

```bash
grep -rn "\.formatted" src/
grep -rn "token:" src/ | grep -i balance
grep -rn "useBalance" src/
```

Every `.formatted` reference must be replaced. Every `token:` parameter must become `contract:`.
