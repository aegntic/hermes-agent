# When Browser-Session Rehydration Fails on Encrypted Cookies

## Symptom

You're reusing the user's live Brave profile. Native Brave has a working
authenticated session for the target site (e.g. Cloudflare dashboard, Google
Workspace admin, GitHub via SSO). You launch cloakbrowser against the real
`~/.config/BraveSoftware/Brave-Browser/Default`, navigate to the target, and:

- URL becomes `https://<site>/login?redirect_uri=...`
- Page DOM contains 10+ "login"/"Sign in" tokens
- A profile-scoped cookie dump shows the cookie EXISTS in the `Cookies`
  SQLite file with a non-empty value, but the site still treats you as
  unauthenticated
- The target page is rendered server-side as the unauthenticated variant —
  no JS-rendered content from the authenticated SPA appears

## Why

Brave (and Chrome) encrypt the `Cookies` SQLite file with a key derived from
the binary's own keychain/secrets. cloakbrowser's bundled Chromium uses a
different binary, keychain, and key derivation. It can read the SQLite file
but cannot decrypt the cookie values. The site sees an empty/garbled
`Cookie:` header and falls back to the sign-in flow.

The "real-profile method" trick that fixes *plaintext* cookie reuse (or
cookies that don't depend on binary-bound encryption) does NOT fix this
case. Empirically confirmed: Brave profile with a valid Cloudflare session
cookie, launched via `launch_persistent_context(executable_path=
cloak_binary)`, still redirected to `dash.cloudflare.com/login`.

## What does NOT work

1. **Re-login inside cloakbrowser** — the new session gets persisted with
   cloakbrowser's key derivation, which won't decrypt next time either. You
   trade one broken session for another broken session.
2. **Profile copy** — fails for the same reason, plus other reasons in
   `brave-profile-reuse.md`.
3. **Cookie decryption with browser internals** — there is no public
   Chromium API to query the OS keychain for the per-binary cookie
   encryption key. Belt-and-suspenders: the cookie *file format* also
   differs across Brave versions.
4. **Looping through more login attempts / different launch flags** — same
   wall, different angle.

## What DOES work — API token path

For most major SaaS dashboards (Cloudflare, GitHub, Vercel, Stripe,
Notion, Linear, Google Cloud, Cloudflare Workers, Cloudflare R2, etc.) the
official REST/GraphQL API is the right path when browser rehydration
fails. Token scopes are tight (e.g. `Zone:DNS:Edit`), audit trails are
cleaner than screen-scraped dashboard clicks, and there's no session to
lose.

### Pattern

```bash
# 1. user stores a scoped API token in ~/.env (chmod 600)
echo 'CF_API_TOKEN=***' >> /home/ae/.env
chmod 600 /home/ae/.env

# 2. agent sources the env (never paste the token in chat)
set -a; source /home/ae/.env; set +a

# 3. drive the API directly with curl or python requests
curl -sS -H "Authorization: Bearer $CF_API_TOKEN" \
     -H "Content-Type: application/json" \
     https://api.cloudflare.com/client/v4/zones?name=socialskills.ninja
```

```python
# python equivalent
import os, requests
H = {"Authorization": f"Bearer {os.environ['CF_API_TOKEN']}",
     "Content-Type": "application/json"}

# find zone
z = requests.get("https://api.cloudflare.com/client/v4/zones",
                 params={"name": "socialskills.ninja"}, headers=H).json()
zone_id = z["result"][0]["id"]

# list ALL records — DO NOT filter by type=CNAME.
# Cloudflare Tunnel records have type "Tunnel", not "CNAME",
# and they store the friendly tunnel name in `content`, NOT
# <tunnel-id>.cfargotunnel.com. Filtering on type=CNAME misses them.
recs = requests.get(f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records",
                    headers=H).json()

# detect tunnel records by their type, or by a known tunnel-name substring
tunnel_recs = [r for r in recs["result"] if r.get("type") == "Tunnel"]
# OR: tunnel_recs = [r for r in recs["result"]
#                    if "social-skills" in r.get("content", "")]

# delete them
for r in tunnel_recs:
    requests.delete(f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records/{r['id']}",
                    headers=H)

# add A records pointing at the new target
for name in ("@", "www"):
    requests.post(f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records",
                  headers=H,
                  json={"type": "A", "name": name, "content": "76.76.21.21",
                        "proxied": False, "ttl": 1, "comment": "Vercel"})
```

**Env-var-first token loading** (preferred over file-read in code): the
script reads the token from `os.environ.get("CF_API_TOKEN")` (or whatever
project-specific key the user set). The script never opens the `.env`
file directly — that way the token value never appears in script
source, in a saved artifact, or in a log buffer. Only the env var name
travels.

### Cloudflare API token forms (don't get caught)

- **Scoped API token**: prefix `cfat_` or `cfut_`, ~53 chars total.
  Auth via `Authorization: Bearer ***. Has a `not_before` field in
  `/user/tokens/verify` that the verify endpoint ignores but zone
  endpoints enforce — a token with `not_before` in the future will
  verify as `status: active` but every zone/dns call returns 403
  with code 9109 "Invalid access token". Always read `not_before`
  before declaring a token usable.
- **Global API Key**: bare 37 hex chars, no prefix. Does NOT work
  with `Authorization: Bearer`. Must use `X-Auth-Email` +
  `X-Auth-Key` headers, AND the user's account email. If the API
  rejects `Bearer` with code 6111 "Invalid format for Authorization
  header", you're holding a Global Key, not a scoped token.
- **Quick triage** of a token from `.env`: read its length and
  prefix. 53 chars + `cfat_`/`cfut_` prefix = scoped. 37 hex chars
  no prefix = Global Key. Anything else = pasted wrong or expired.

### Cloudflare DNS repoint traps

1. **Tunnel records are NOT CNAMEs.** They show as `Type: Tunnel`
   in the dashboard with the friendly tunnel name as `Content`,
   NOT `<tunnel-id>.cfargotunnel.com`. Searching the API with
   `?type=CNAME` returns empty for these. Filter on
   `r["type"] == "Tunnel"` (after listing all records) or on a
   known tunnel-name substring in `r["content"]`.

2. **BIND zone import is additive only.** Clicking Import in the
   DNS dashboard adds the parsed records; it does NOT remove
   existing ones. For an atomic "delete tunnel, add A records"
   operation, use the API (preferred) or do the deletes manually
   before importing a BIND file. BIND files do NOT carry proxy
   state — the import defaults A records to DNS-only (grey cloud).
   To get proxied records back, edit the row in the dashboard or
   POST via API with `proxied: true`.

3. **Verify the token before doing destructive deletes.** One
   call to `/user/tokens/verify` (read-only) catches expired,
   wrong-scope, or future-dated tokens before you try to delete
   records. Pre-flight:

   ```python
   from datetime import datetime, timezone
   r = requests.get("https://api.cloudflare.com/client/v4/user/tokens/verify",
                    headers=H).json()
   if not r["success"]:
       raise SystemExit(f"token bad: {r['errors']}")
   nb = r["result"].get("not_before")
   if nb:
       nb_dt = datetime.fromisoformat(nb.replace("Z", "+00:00"))
       if nb_dt > datetime.now(timezone.utc):
           raise SystemExit(f"token not active until {nb}")
   ```

### Minimum scope the user needs to grant

For Cloudflare DNS work, `Zone:DNS:Edit` on the target zone is sufficient.
No Account-level, Worker, or Tunnel scopes required for record changes.

For other SaaS:
- **Vercel**: project token (Settings → Tokens) with deployment scope
- **GitHub**: fine-grained PAT with `contents:write` and `pull_requests:write`
- **Stripe**: restricted API key (read/write on the resources you touch)
- **Notion**: internal integration token scoped to specific pages
- **Linear**: personal API key with relevant issue/project scopes

Always have the user store the token in `~/.env` (chmod 600), never paste
in chat. The agent sources it via `set -a; source ~/.env; set +a`.

## When to fall back from browser to API

The decision tree:

1. Can the operation be expressed as a single API call? → API. Done.
2. Is it a multi-step UI flow with no API equivalent (e.g. design tooling,
   video editor, drag-and-drop page builder)? → Browser, accept the
   session rehydration risk, plan for manual login if needed.
3. Is it a hybrid (e.g. create a record via API, then visually verify the
   dashboard shows it)? → API for the write, browser with a fresh
   **unauthenticated** session for the screenshot. Don't expect to land
   authenticated.

## Lesson: detect early, don't burn time on re-login

A `page.content()` dump that returns the sign-in DOM after 3-5 seconds is
the diagnostic. Stop, switch to API. Don't iterate on launcher flags,
profile copies, or `humanize=True` — the encryption wall doesn't have a
flag to bypass.
