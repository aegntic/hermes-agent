# Diagnostic Checklist for Polymarket-Auto Dashboard

## 1. API Health Check

**Endpoint**: `GET /api/health`  
**Expected**: `200 OK` with JSON `{ "status": "ok", "timestamp": "..." }`  

**Troubleshooting**:
- **No response / timeout**: Verify Node process is running (`ps aux | grep next`).  
- **500 error**: Check logs (`tail -f server.log`) for stack traces.  
- **Empty response**: Ensure `fetchMarkets` returns data; inspect `src/lib/polymarket-api.ts`.

## 2. DNS Hijack Bypass

- Verify DNS overrides in `src/lib/polymarket-api.ts`:
  ```ts
  const DNS_OVERRIDES = {
    'gamma-api.polymarket.com': '104.18.33.93',
    'api.polymarket.com': '104.18.33.93',
    'clob.polymarket.com': '104.18.33.93',
  };
  ```
- Use `dig` to confirm current IPs:
  ```bash
  dig +short gamma-api.polymarket.com @1.1.1.1
  ```

## 3. Edge Scoring

- **Endpoint**: `GET /api/edge-score?limit=5&minEdge=500&risk=true`
- **Required**: `XAI_API_KEY` in `.env`.
- **Fallback**: If key missing, returns `trueProbability: 0.5`, `confidence: 40`.

## 5. Wallet & Auth

- **YouTube OAuth**: Ensure `NEXTAUTH_URL` matches the public URL.
- **Session persistence**: Verify `NEXTAUTH_SECRET` is set and not rotating unexpectedly.

## 6. Build & Deploy

```bash
# Clean slate
rm -rf .next node_modules
bun install
npx prisma generate
npx next build
NODE_ENV=production npx next start -p 3000
```

## 5. Monitoring

- **Process**: `proc_<id>` (Hermes session ID) – check via `ps aux | grep next`.
- **Logs**: `tail -f server.log | jq .` for structured logs.
- **Health endpoint**: `curl -s http://localhost:3000/api/health`.

---

*Keep this checklist in `references/` for quick reference during debugging.*