# Zustand Store Update Pattern

## Adding New State to Existing Store

When adding wallet connection state (or any new state) to a Zustand store:

### 1. Add to Interface
```typescript
interface DashboardStore {
  // NEW: Wallet connection state
  walletAddress: string | null
  walletBalance: number | null
  
  // Existing state...
  liveTrades: Trade[]
  // ...
  
  // NEW: Action to update wallet
  setWalletConnection: (address: string | null, balance?: number) => void
  
  // Existing actions...
  addLiveTrade: (trade: Trade) => void
  // ...
}
```

### 2. Add Initial Values in create() call
```typescript
export const useDashboardStore = create<DashboardStore>((set) => ({
  // NEW initial state
  walletAddress: null,
  walletBalance: null,
  
  // Existing initial state
  liveTrades: [],
  // ...
```
CRITICAL: Initial values MUST be added here, or TypeScript will error:
`Type '{...}' is missing the following properties from type 'DashboardStore': walletAddress, walletBalance, setWalletConnection`

### 3. Add Implementation
```typescript
  // NEW implementation
  setWalletConnection: (address, balance?) =>
    set((state) => ({
      walletAddress: address,
      walletBalance: balance !== undefined ? balance : state.walletBalance,
    })),
    
  // Existing implementations...
  addLiveTrade: (trade) => set(...),
  // ...
}))
```

## Common Error Pattern

**Error**: `Type '{...}' is missing properties from type 'DashboardStore'`

**Cause**: Added to interface but forgot initial values in `create()` or forgot implementation function.

**Fix**: Ensure all three parts are updated:
1. Interface definition
2. Initial values in `create((set) => ({...}))`
3. Implementation function

## With Existing TypeScript Error

If store has existing TS errors (like missing properties), fix them first before adding new state. The error message will show ALL missing properties.
