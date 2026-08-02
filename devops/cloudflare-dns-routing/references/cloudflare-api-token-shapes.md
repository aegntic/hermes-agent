# Cloudflare API Token Shapes

Three token types, three auth schemes, multiple ways to fail. This is the cheat sheet.

## Quick reference

| Token type | Format | Auth header | Get one |
|---|---|---|---|
| **Scoped API token** | 40 chars, `cfat_...` or `cfut_...` prefix | `Authorization: Bearer <token>` | dash.cloudflare.com → My Profile → API Tokens → Create Token |
| **Global API Key** | 37 hex chars (no prefix) | `X-Auth-Email: <email>` + `X-Auth-Key: <key>` | dash.cloudflare.com → My Profile → API Tokens → "View Global API Key" |
| **R2 / Account token** | various, usually 40+ chars | depends — often `Authorization: Bearer` but bound to a specific account | Account-level tokens in R2 dashboard |

## How to tell which you have (without leaking the value)

```python
import re
TOKEN = "..."  # from env or .env
if re.match(r"^cf[a-z]{2}_[A-Za-z0-9_-]{30,}$", TOKEN):
    print("scoped token — use Authorization: Bearer")
elif re.match(r"^[0-9a-f]{37}$", TOKEN):
    print("Global API Key — use X-Auth-Key + X-Auth-Email")
else:
    print("unknown shape — check the dashboard for the right header")
```

## The `not_before` gotcha

**Symptom:** `GET /user/tokens/verify` returns `status: active`. Every other API call returns `403 code 9109 "Invalid access token"`.

**Cause:** the token has a `not_before` field that's in the future. The verify endpoint doesn't check it. The zone/auth APIs do.

**Fix:** read `result.not_before` from the verify response and refuse to use the token if it's after `now`. Either:
- Rotate the token with `not_before: now` (in the dashboard: "Start date: Immediately")
- Or wait until `not_before` passes (could be days/weeks)

```python
from datetime import datetime, timezone
not_before = data["result"]["not_before"]  # "2026-08-31T00:00:00Z"
nb = datetime.fromisoformat(not_before.replace("Z", "+00:00"))
if nb > datetime.now(timezone.utc):
    raise SystemExit(f"token not active until {not_before}")
```

## Common error code mapping

| Code | Meaning | Action |
|---|---|---|
| 6003 + 6111 | "Invalid format for Authorization header" | Wrong token shape. Probably trying to use Global API Key with Bearer. Switch to X-Auth-Key + X-Auth-Email, or use a scoped token. |
| 9103 | "Unknown X-Auth-Key or X-Auth-Email" | Email/key combo doesn't match. Re-check both. |
| 9106 | "Missing X-Auth-Email header" | Used X-Auth-Key without the email. Add the email. |
| 9109 | "Invalid access token" | Token expired, revoked, or not_before is in the future. |
| 10000 | "This API Token is valid and active" | From /user/tokens/verify only — does NOT mean zone calls will succeed. |

## Where to source the token from disk

```bash
# .env file (chmod 600)
grep -E '^CLOUDFLARE_API_TOKEN=' /path/to/.env

# Cloudflare env var convention used by many tools
CLOUDFLARE_API_TOKEN=cfat_...

# NEVER use ~/.cloudflared/*.json — those are tunnel credentials, not API tokens
```

## Storing tokens safely

- `.env` with `chmod 600`. Load in scripts via `source` or your language's dotenv loader.
- macOS Keychain, Linux `secret-tool` (libsecret), or 1Password CLI for production.
- Never paste into a chat or commit to git.
- Use scoped tokens per-tool, not a Global API Key, so revocation is granular.
