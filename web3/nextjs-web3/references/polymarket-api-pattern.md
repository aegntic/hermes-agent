# Polymarket API Client Pattern

## Base URL
`https://gamma-api.polymarket.com`

## Key Endpoints
- `GET /markets?limit=N` — List markets
- `GET /trades?market=<conditionId>` — Market trades
- `GET /orderbook?token_id=<tokenId>` — Live orderbook

## Client Pattern

```typescript
const GAMMA_API_BASE = 'https://gamma-api.polymarket.com'

export interface PolymarketMarket {
  conditionId: string
  question: string
  slug: string
  active: boolean
  outcomePrices: string[] // ["0.23", "0.77"] for YES/NO
  volume: number
  tags: string[]
}

export async function fetchMarkets(options?: {
  limit?: number
  active?: boolean
}): Promise<PolymarketMarket[]> {
  const params = new URLSearchParams()
  if (options?.limit) params.set('limit', options.limit.toString())
  
  try {
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 10000)
    
    const res = await fetch(`${GAMMA_API_BASE}/markets?${params.toString()}`, {
      signal: controller.signal,
      headers: { 'User-Agent': 'AppName/1.0' },
    })
    
    clearTimeout(timeout)
    if (!res.ok) throw new Error(`Failed: ${res.status}`)
    
    return await res.json()
  } catch (error: any) {
    console.error('[API] Error:', error?.message || error)
    return [] // Graceful fallback
  }
}
```

## Normalization Pattern

```typescript
export function normalizeMarket(pm: PolymarketMarket) {
  const yesPrice = parseFloat(pm.outcomePrices?.[0] || '0.5')
  const noPrice = parseFloat(pm.outcomePrices?.[1] || '0.5')
  
  return {
    id: pm.conditionId,
    title: pm.question,
    yesPrice,
    noPrice,
    volume: pm.volume || 0,
    // ... map to internal interface
  }
}
```

## Pitfalls
- **SSL cert hostname mismatch** — `gamma-api.polymarket.com` cert may not match; handle gracefully
- **`next` property in `fetch()`** — Next.js-specific, causes TypeScript errors; use standard `cache` option
- **Empty array fallback** — Return `[]` on error to trigger simulation mode in UI
