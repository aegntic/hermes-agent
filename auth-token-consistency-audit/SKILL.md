---
name: auth-token-consistency-audit
description: Audit authentication token consistency across a codebase to prevent 401/403 errors — env var precedence, Authorization header wiring, and stale bearer-token (server-side revocation) diagnostics.
category: security
---

# Auth Token Consistency Audit (universal)

Use for 401/403 errors from authenticated API/MCP calls, suspected env-var
inconsistency between config and code, or bearer tokens that decode as valid
(exp in the future) yet get rejected by the server.

## When to Use
- 401/403 from API or MCP calls after a working period
- Different components read different token env vars
- Deploying auth changes; verifying doc/code consistency
- Token decodes valid (not expired) but server says "not authorized"

## Procedure

### 1. Token read inventory
Find every env var read for auth tokens and record name, file, fallback:
```bash
grep -rn "API_KEY\|AUTH_TOKEN\|AUTH_TOKEN\|BEARER" --include="*.py" --include="*.sh" --include="*.ts" .
```

### 2. Call tracing
Find every outbound authenticated call. For each site, capture: calling
function, which variable builds the Authorization header, whether it matches
step 1.

### 3. Mismatch detection
Flag: different vars read vs. used in calls; missing Authorization headers;
vars read but unset in deploy env; startup checks using different vars than
runtime paths; inverted missing-token warning logic.

### 4. Resolution — single source of truth
Establish one precedence (e.g. PRIMARY first, then SECONDARY, then TERTIARY).
Apply identically in: main/daemon init, agent init, config load, child-process
env propagation. Warn only when NO token is found.

### 5. Stale bearer token (server-side revocation)
Some servers revoke older bearer tokens on re-login. The JWT `exp` may be
months out, but the server returns "User not authorized" / "INTERNAL".

Diagnose by comparing two tokens' `jti` and `iat` (issued-at):
```python
import json, base64

def decode_jwt(tok):
    p = tok.split(".")[1]
    p += "=" * (4 - len(p) % 4)
    return json.loads(base64.urlsafe_b64decode(p))

c = decode_jwt(TOKEN)
print(c["jti"], c["iat"], c.get("sub") or c.get("user"))
```
Higher `iat` = newer (likely valid). Test the newer token directly against an
`initialize`/handshake call. Fix = replace the stale token at the canonical
source (e.g. the project `.env`). Note: takes effect on the NEXT session —
connections already initialized with the old token can't be retroactively fixed.

## Verification
Restart dependent services; confirm no auth errors in logs; confirm child
processes inherit the correct token; for stale-token case, confirm the newer
token is accepted by a fresh handshake.
