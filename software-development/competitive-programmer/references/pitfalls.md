# Competitive Programmer — Pitfalls & Lessons

## Execution Pitfalls (from Polymarket session 2026-05-02)

### SDK TypeScript Errors
**Problem**: Installing `@types/package` or SDKs like `openai` can break Next.js builds with TS errors:
- `esModuleInterop` errors
- `Private identifiers are only available when targeting ES2015+`
- `@types/react` module errors

**Fix**: Use plain `fetch()` for OpenAI-compatible APIs (xAI, etc.) instead of SDK when build breaks.
```typescript
// ❌ Avoid
import OpenAI from 'openai'
const client = new OpenAI({ apiKey: '...' })

// ✅ Use instead
const response = await fetch('https://api.x.ai/v1/chat/completions', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${key}` },
  body: JSON.stringify({ model: 'grok-4.20', messages: [...] })
})
```

---

### Temp Directory Trap
**Problem**: Extracting repos to `/tmp` or other ephemeral locations causes confusion. User asked: "why is it in /tmp ?"

**Fix**: Always confirm repo location with user BEFORE starting work.
```bash
# ✅ Correct pattern
cd ~/AE/01_Laboratory/
# Extract/move repo here
mv /tmp/repo-name ./repo-name

# ❌ Avoid
cp -r /some/path /tmp/repo  # Ephemeral, confusing
```

---

### Server Restart Loops
**Problem**: When restarting dev servers (Next.js `bun run dev`), old processes may hold ports.

**Fix**: Always clear ports before restart.
```bash
# Kill processes on port 3000
lsof -ti :3000 | xargs -r kill -9

# Or kill all next processes
pkill -f "next dev"

# Check server log for "EADDRINUSE"
tail -20 /tmp/dev.log
```

---

### WebSocket Error Spam
**Problem**: When no WebSocket server exists, `socket.io-client` spams console with connection errors.

**Fix**: Limit reconnection attempts, use `console.debug()` not `console.error()`.
```typescript
const socket = io({
  transports: ['websocket', 'polling'],
  reconnection: true,
  reconnectionAttempts: 5, // NOT Infinity
  timeout: 10000,
})

socket.on('connect_error', (error: any) => {
  // Silent — expected when no WS server
  if (!socket.connected) {
    console.debug('[WS] Connection failed (expected if no server):', error?.message)
  }
})
```

---

### Build Verification Pattern
**Problem**: Making multiple changes without verifying build causes cascading errors.

**Fix**: Verify build after EACH phase.
```bash
# After each phase:
bun run build  # ✅ Must pass

# If build fails:
# 1. Fix errors
# 2. Re-verify build
# 3. ONLY THEN proceed to next phase
```

---

## Session-Specific Patterns

### xAI Grok Integration (2026-05-02)
- Model: `grok-4.20` (or `grok-4.3`)
- API: OpenAI-compatible endpoint `https://api.x.ai/v1/chat/completions`
- Cost: ~$0.0009 per agent decision
- Free tier: 50 queries/day

### Wallet Generation (viem/accounts)
```typescript
import { generateMnemonic, mnemonicToAccount, english } from 'viem/accounts'

const mnemonic = generateMnemonic(english, 128) // 12 words
const account = mnemonicToAccount(mnemonic)
const address = account.address
const privateKey = `0x${Buffer.from(account.getHdKey()?.privateKey).toString('hex')}`
```

**Important**: Must import `english` wordlist — without it, `generateMnemonic()` fails with "expected array of 2048 strings".
