---
type: reference
source: session-2026-07-31
slug: codex-multi-auth
---

# codex-multi-auth — Session Notes (2026-07-31)

## Context

User shared: https://github.com/ndycode/codex-multi-auth

Cloned locally to `/home/ae/codex-multi-auth`. Explored structure, read key files.

## What Was Explored

### Repository Structure
- 4725-line `index.ts` (plugin host entry)
- `lib/` — core runtime (~50 files)
- `scripts/` — 7 CLI entry points
- `test/` — Vitest suites
- `docs/` — user/reference/release/audit/maintainer docs
- `vendor/` — vendored `@codex-ai/plugin` + `@codex-ai/sdk` shims

### Key Files Read
1. `lib/auth/server.ts` — OAuth callback server on `localhost:1455`, state validation, serves `oauth-success.html`
2. `lib/auth/auth.ts` — PKCE flow, `createAuthorizationFlow`, `exchangeAuthorizationCode`, `decodeJWT`, `refreshAccessToken`
3. `lib/auth/device-auth.ts` — Device-code flow (15-min poll, 403/404 = pending (non-RFC8628), 5s default interval
4. `lib/auth/token-utils.ts` — JWT claim extraction, candidate selection priority: org default non-personal → org default → id_token → non-personal org → token → first
5. `lib/accounts.ts` — 66KB, multi-account pool, health, cooldowns, selection facade
6. `lib/runtime-rotation-proxy.ts` — 55KB, loopback Responses/model proxy, client API key auth, account rotation, streaming SSE forwarding

### OAuth Constants (from `lib/auth/auth.ts`)
```typescript
CLIENT_ID = "app_EMoamEEZ73f0CkXaXp7hrann"
AUTHORIZE_URL = "https://auth.openai.com/oauth/authorize"
TOKEN_URL = "https://auth.openai.com/oauth/token"
REDIRECT_URI = "http://localhost:1455/auth/callback"
SCOPE = "openid profile email offline_access"
```

### Device Auth Constants (from `lib/auth/device-auth.ts`)
```typescript
DEVICE_AUTH_BASE_URL = "https://auth.openai.com"
DEVICE_AUTH_VERIFICATION_URL = "https://auth.openai.com/codex/device"
DEVICE_AUTH_REDIRECT_URI = "https://auth.openai.com/deviceauth/callback"
DEVICE_AUTH_TIMEOUT_MS = 15 * 60 * 1000  // 15 min
DEVICE_AUTH_DEFAULT_INTERVAL_MS = 5_000  // 5s
```

### Account Selection Priority (`lib/auth/token-utils.ts:242-273`)
1. Org default that is NOT personal
2. Org default (any)
3. id_token candidate
4. Non-personal org candidate
5. Token candidate
6. First candidate

### Build & Test
```bash
npm run build          # tsc + copy oauth-success.html
npm run typecheck      # tsc --noEmit
npm run lint           # eslint (ts + scripts)
npm run test           # vitest run --maxWorkers=1
```

### Package Manager
- npm (has `package-lock.json`)
- Node ≥18.17, ESM only (`"type": "module"`)

### Binaries
| Command | Script |
|---------|--------|
| `mcodex` | scripts/mcodex.js |
| `codex-multi-auth-codex` | scripts/codex.js |
| `codex-multi-auth-app-launcher` | scripts/codex-app-launcher.js |
| `codex-multi-auth` | scripts/codex-multi-auth.js |

## Vault Integration

Created wiki page: `/home/ae/AE/03_Vault/wiki/codex-multi-auth.md`
Linked from: `/home/ae/AE/03_Vault/wiki/index.md`