# Wallet Menu Component Pattern (with Chain Switching)

Full header dropdown for wallet connect/disconnect/balance/chain switching.
Used in polymarket-auto at `src/components/dashboard/WalletMenu.tsx`.

## Dependencies
- `@rainbow-me/rainbowkit` — `useConnectModal`
- `wagmi` — `useAccount`, `useBalance`, `useDisconnect`, `useSwitchChain`
- `wagmi/chains` — target chain imports (e.g., `polygon`)
- `framer-motion` — `motion.div`, `AnimatePresence`
- `lucide-react` — icons

## Key Patterns

### Auto-Switch on Connect
```typescript
const { address, isConnected, chainId } = useAccount()
const { switchChain } = useSwitchChain()
const isWrongChain = isConnected && chainId !== polygon.id

useEffect(() => {
  if (isConnected && chainId && chainId !== polygon.id && switchChain) {
    switchChain({ chainId: polygon.id })
  }
}, [isConnected, chainId, switchChain])
```

### Force Polygon Balance Queries
```typescript
const { data: usdcBal } = useBalance({
  address,
  token: '0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174',
  chainId: polygon.id,  // Always query Polygon
})
const { data: maticBal } = useBalance({ address, chainId: polygon.id })
```

### Outside-Click Close
```typescript
const menuRef = useRef<HTMLDivElement>(null)
useEffect(() => {
  function handleClick(e: MouseEvent) {
    if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
      setOpen(false)
    }
  }
  if (open) document.addEventListener('mousedown', handleClick)
  return () => document.removeEventListener('mousedown', handleClick)
}, [open])
```

### Disconnect + Store Cleanup
```typescript
const handleDisconnect = () => {
  disconnect()        // wagmi disconnect
  setWalletConnection(null)  // Zustand store cleanup
  setOpen(false)
}
```

### Chain Badge Colors
```typescript
const chainColor = chainId === polygon.id ? '#8247e5' : '#627eea'
```

## Trigger States
- Disconnected: `Wallet icon + "Connect"`
- Connected (right chain): `green dot + 0x1234...5678 + "Polygon"`
- Connected (wrong chain): `yellow triangle + 0x1234...5678 + "Ethereum"`

## Dropdown Sections (Connected)
1. Address row with copy button + chain badge + connected indicator
2. Wrong chain warning (conditional) with manual "Switch to Polygon" button
3. Balance grid: USDC + POL (always query Polygon)
4. Actions: View on Polygonscan, Disconnect
