# Polymarket API Integration Pattern

## Problem
External API (Polymarket Gamma API) had SSL cert hostname mismatch and DNS issues in certain environments.

## Solution: `fetchWithFallback()` Pattern

When an API endpoint has SSL/cert issues, implement multiple fallback endpoints:

```typescript
const ENDPOINTS = [
  'https://gamma-api.polymarket.com',
  'https://api.polymarket.com',
  'https://clob.polymarket.com',
]

async function fetchWithFallback(path: string): Promise<Response> {
  let lastError: Error | null = null
  
  for (const base of ENDPOINTS) {
    try {
      const controller = new AbortController()
      const timeout = setTimeout(() => controller.abort(), 5000)
      
      const res = await fetch(`${base}${path}`, {
        signal: controller.signal,
        headers: { 'User-Agent': 'YourApp/1.0' },
      })
      
      clearTimeout(timeout)
      if (res.ok || res.status !== 301) return res
    } catch (error: any) {
      lastError = error
    }
  }
  
  throw lastError || new Error('All endpoints failed')
}
```

## xAI / OpenAI-Compatible API Pattern

When SDK causes TypeScript errors, use plain `fetch()`:

```typescript
const response = await fetch('https://api.x.ai/v1/chat/completions', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${process.env.XAI_API_KEY}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'grok-4.20',
    messages: [{ role: 'user', content: '...' }],
    temperature: 0.3,
  }),
})

const data = await response.json()
```

## Verification Checklist
- [ ] Test API endpoint manually with `curl -v` before coding
- [ ] Check for SSL errors: `curl -k` to test if it's cert vs connectivity
- [ ] Verify API key works: test with minimal request first
- [ ] Always return text summary after tool calls (don't leave user staring at nothing)
