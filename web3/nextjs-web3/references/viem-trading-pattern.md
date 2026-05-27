# viem Trading Service Pattern

## Key Concepts
- **PublicClient** — reads blockchain state
- **WalletClient** — signs transactions (requires connected wallet)
- **getContract** — creates typed contract instance with ABI

## Contract Addresses (Polygon Mainnet)
```typescript
export const CONTRACTS = {
  conditionalTokens: '0x4D97DC6B1D9f8AD0a0a69377c3C299C69B32a3' as const,
  usdc: '0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174' as const,
  clob: '0x7dE91Bd53FbEaCBa3FbC5D9379c47dA95aF51' as const,
}
```

## USDC Approval Flow
Always check/approve USDC before trading:
```typescript
// Check allowance
const allowance = await contract.read.allowance([
  walletClient.account!.address,
  spender as `0x${string}`,
])

// Approve if needed
if (allowance < requiredAmount) {
  const hash = await contract.write.approve([spender, amount])
}
```

## Trading Pattern
```typescript
import { getContract, parseAbi, type WalletClient, type PublicClient } from 'viem'
import { polygon } from 'wagmi/chains'

const CLOB_ABI = parseAbi([
  'function createOrder(uint256 marketId, uint8 outcome, uint256 price, uint256 size) returns (uint256)',
])

export async function placeTrade(
  publicClient: PublicClient,
  walletClient: WalletClient,
  params: { marketId: string; outcome: 'YES' | 'NO'; price: number; size: number }
): Promise<{ success: boolean; transactionHash?: string }> {
  try {
    // Convert to wei (USDC has 6 decimals)
    const priceWei = BigInt(Math.round(params.price * 1_000_000))
    const sizeWei = BigInt(Math.round(params.size * 1_000_000))
    
    // Map outcome to number (0 = NO, 1 = YES)
    const outcomeNum = params.outcome === 'YES' ? 1 : 0
    
    const contract = getContract({
      address: CONTRACTS.clob,
      abi: CLOB_ABI,
      client: { public: publicClient, wallet: walletClient },
    })
    
    const hash = await contract.write.createOrder([
      BigInt(params.marketId),
      outcomeNum,
      priceWei,
      sizeWei,
    ])
    
    return { success: true, transactionHash: hash }
  } catch (error: any) {
    console.error('[Trading] Error:', error)
    return { success: false }
  }
}
```

## Hook Pattern (React)
```typescript
'use client'

import { useWalletClient, usePublicClient } from 'wagmi'
import { placeTrade } from '@/lib/trading-service'

export function usePolymarketTrading() {
  const { data: walletClient } = useWalletClient()
  const publicClient = usePublicClient()
  
  const isReady = !!walletClient && !!publicClient

  const executeTrade = async (params) => {
    if (!walletClient || !publicClient) {
      return { success: false, error: 'Wallet not connected' }
    }
    return placeTrade(publicClient, walletClient, params)
  }

  return { isReady, executeTrade }
}
```

## Pitfalls
- **USDC decimals** — 6 decimals (not 18 like ETH)
- **Outcome mapping** — Check if contract uses 0/1 or strings
- **Gas fees** — Need MATIC for gas (not USDC)
- **User rejection** — Always wrap in try/catch, show toast notification
