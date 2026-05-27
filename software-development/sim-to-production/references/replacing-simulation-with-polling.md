# Replacing Dead WebSocket/Simulation with React Query Polling

## Pattern

When a Next.js app has simulation or WebSocket code that was never fully wired (or the WS server was never deployed), replace it with React Query polling hooks that feed the same Zustand store.

## Steps

1. **Identify the dead layer**: Grep for simulation/WebSocket imports in active components:
   ```bash
   grep -rn 'useSimulation\|useWebSocket' src/ --include='*.tsx'
   ```

2. **Create polling hook** (`src/hooks/useLiveData.ts`):
   - Use `useQuery` from `@tanstack/react-query` for each data source
   - Set appropriate `refetchInterval` (markets 30s, scores 90s, wallets 60s)
   - Add `staleTime` slightly below refetchInterval for smooth UX
   - Sync results into Zustand store via `useEffect` (same store actions the simulation used)

3. **Swap in page**: Replace `useWebSocket()` with `const liveData = useLiveData()`

4. **Keep dead files for reference**: Don't delete immediately — leave `useSimulation.ts` and `useWebSocket.ts` until Phase 3 is fully verified. They serve as documentation of the data shape.

## Hook Template

```typescript
'use client'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useDashboardStore } from '@/lib/store'

async function fetchData(endpoint: string) {
  const res = await fetch(endpoint)
  if (!res.ok) return []
  const data = await res.json()
  return Array.isArray(data) ? data : []
}

export function useLiveData() {
  const queryClient = useQueryClient()
  const { updateStore } = useDashboardStore()

  const marketsQuery = useQuery({
    queryKey: ['markets'],
    queryFn: () => fetchData('/api/markets?limit=50'),
    refetchInterval: 30_000,
    staleTime: 15_000,
  })

  // Sync to store on data change
  useEffect(() => {
    if (marketsQuery.data) {
      marketsQuery.data.forEach(m => updateStore(m))
    }
  }, [marketsQuery.data, updateStore])

  return { refetch: () => queryClient.invalidateQueries({ queryKey: ['markets'] }) }
}
```

## Gotchas

- React Query must be wrapped by `QueryClientProvider` (already in Providers.tsx for RainbowKit apps)
- Don't over-poll. 30s is fine for markets. Edge scoring is expensive (AI calls) — use 90s minimum
- Return `refetch` function so the dashboard can manually refresh on user action
- Use `retry: 2` on queries, not infinite — avoids hammering a down API
