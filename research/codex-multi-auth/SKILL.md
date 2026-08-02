---
name: codex-multi-auth
description: Codex CLI multi-account OAuth manager with rotation proxy.
category: research
---

# codex-multi-auth

**Codex CLI multi-account OAuth manager** with account switching, health checks, runtime rotation, diagnostics, and recovery tools for the official `@openai/codex` CLI.

> Repository: https://github.com/ndycode/codex-multi-auth  
> Local clone: `/home/ae/codex-multi-auth`  
> Version: 2.8.0  
> License: MIT with Usage Disclaimer

## When to Use

- Researching or configuring multi-account OAuth for Codex CLI
- Understanding account selection/rotation algorithms
- Debugging runtime rotation proxy issues
- Working with packaged Codex app bind (`config.toml` rewrite)
- Integrating with local governance (usage ledger, budgets, policies)

## Architecture Overview

```
scripts/                    # CLI entry points (bin)
├── codex-multi-auth.js    # Main account manager CLI
├── codex.js               # Wrapper: auth local, rest forwards to official Codex
├── mcodex.js              # Convenience launcher → codex.js
├── codex-routing.js       # Auth command routing + compat aliases
├── codex-bin-resolver.js  # Official Codex binary discovery
├── codex-app-router.js    # Persistent localhost router for packaged Codex app
└── codex-app-launcher.js  # Windows/macOS launcher routing

index.ts                   # @codex-ai/plugin host entry

lib/
├── auth/                  # OAuth PKCE, callback server (port 1455), device auth
├── runtime/               # Codex CLI/app integration, rotation proxy, app bind
├── request/               # Request transform, SSE, failover, backoff
├── storage/               # V3 account storage, migrations, backup/restore
├── policy/                # Budgets, tags, routing profiles, runtime composition
├── usage/                 # Local usage ledger, pricing, redaction
├── accounts.ts            # Multi-account pool, health, cooldowns, selection
├── rotation.ts            # Hybrid: pin → sequential|affinity → hybrid → scan
├── runtime-rotation-proxy.ts  # Loopback Responses/model proxy with rotation
└── codex-manager/         # CLI dispatcher + settings panels
```

## Key Features

| Feature | Implementation |
|---------|---------------|
| Multi-account OAuth | PKCE flow, localhost:1455 callback, device-code fallback |
| Account selection | Pin → sequential/affinity → hybrid → scan (health scoring + cooldowns) |
| Runtime rotation | Loopback proxy (`codex-multi-auth-runtime-proxy`) with token refresh, SSE forwarding |
| Packaged app bind | Reversible `config.toml` bind to persistent localhost router |
| Local governance | Usage ledger (JSONL), budgets, account policies, routing profiles, capability matrix |
| CLI commands | 20+ commands: account, best, bridge, budget, check, config-explain, debug-bundle, forecast, history, init-config, integrations, models, monitor, report, rotation, status, switch, uninstall, unpin, usage, verify, why-selected, workspace |

## Build & Test

```bash
npm run build          # tsc + copy oauth-success.html
npm run typecheck      # tsc --noEmit
npm run lint           # eslint (ts + scripts)
npm run test           # vitest run --maxWorkers=1
```

## Entry Points (bin)

| Command | Script | Purpose |
|---------|--------|---------|
| `codex-multi-auth` | scripts/codex-multi-auth.js | Account manager CLI |
| `codex-multi-auth-codex` | scripts/codex.js | Wrapper: local auth, forwards rest to official Codex |
| `mcodex` | scripts/mcodex.js | Convenience launcher → codex.js |
| `codex-multi-auth-app-launcher` | scripts/codex-app-launcher.js | Windows/macOS launcher routing |

## OAuth Flow

1. `createAuthorizationFlow()` — generates PKCE pair + state, builds auth URL with `prompt=login` when forcing new login
2. `startLocalOAuthServer({state})` — HTTP server on `localhost:1455/auth/callback`, validates state, serves `oauth-success.html`
3. `exchangeAuthorizationCode(code, verifier)` — POST to `https://auth.openai.com/oauth/token` with PKCE verifier
4. `extractAccountId(accessToken)` — decodes JWT, reads `authorization.chatgpt_account_id`
5. `getAccountIdCandidates(accessToken, idToken)` — collects all org/workspace/account candidates from token claims

## Account Storage

- **Format:** V3 (`AccountStorageV3`)
- **Paths:** Per-project (git worktree-aware via `lib/storage/paths.ts`) + global fallback
- **Migrations:** Auto-run on load via `storage/migrations/`
- **Backup/Restore:** `named-backup-export.ts`, `importAccounts`, `exportAccounts`

## Runtime Rotation Proxy

- **File:** `lib/runtime-rotation-proxy.ts`
- **Provider name:** `codex-multi-auth-runtime-proxy`
- **Port:** Dynamic (persisted in status file)
- **Auth:** Client API key validation (hashed bearer tokens via `local-client-tokens.ts`)
- **Rotation:** Account selection via `rotation-account-selection.ts` (pin → sequential|affinity → hybrid → scan)
- **Streaming:** SSE response forwarding with failover via `stream-failover-runtime.ts`

## Config

- **Schema:** Zod schemas in `lib/schemas.ts`
- **Resolution:** `lib/config.ts` — pluginConfig + env overrides (`CODEX_MULTI_AUTH_*`)
- **Explain:** `codex-multi-auth config-explain` command