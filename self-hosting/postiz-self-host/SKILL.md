---
name: postiz-self-host
description: Deploying and configuring a self-hosted Postiz instance with Docker Compose — first admin user via LOCAL auth, OAuth client credentials per platform, CLI auth setup, and connecting existing browser sessions.
---

## What this covers

Deploying Postiz (open-source social media scheduler) on your own infrastructure,
creating the first admin user via the LOCAL provider, authenticating the CLI,
registering OAuth apps for each social platform, and connecting existing browser
sessions.

## Docker Compose Setup

```bash
git clone https://github.com/gitroomhq/postiz-app.git
cd postiz-app
JWT_SECRET=$(openssl rand -hex 32)

cat > .env.instance << EOF
MAIN_URL=http://localhost:4007
FRONTEND_URL=http://localhost:4007
NEXT_PUBLIC_BACKEND_URL=http://localhost:4007/api
JWT_SECRET=$JWT_SECRET
DATABASE_URL=postgresql://postiz-user:postiz-password@postiz-postgres:5432/postiz-db-local
REDIS_URL=redis://postiz-redis:6379
BACKEND_INTERNAL_URL=http://localhost:3000
TEMPORAL_ADDRESS=temporal:7233
IS_GENERAL=true
DISABLE_REGISTRATION=false
STORAGE_PROVIDER=local
UPLOAD_DIRECTORY=/uploads
NEXT_PUBLIC_UPLOAD_DIRECTORY=/uploads
FEE_AMOUNT=0
API_LIMIT=100
EOF

docker compose --env-file .env.instance up -d
```

Services: `postiz` (port 4007), `postiz-postgres`, `postiz-redis`, `temporal`,
`temporal-ui` (port 8080), `spotlight`.

## First User (LOCAL Provider)

The docker image only bundles social OAuth providers (Google, GitHub, Farcaster,
Wallet). LOCAL (email/password) auth is handled in the auth service directly but
you must seed the first user via Postgres:

```bash
HASH=$(docker exec postiz node -e "const bcrypt = require('bcrypt'); console.log(bcrypt.hashSync('YourPassword!', 10));")

docker exec postiz-postgres psql -U postiz-user -d postiz-db-local -c "
INSERT INTO public.\"Organization\" (id, name, \"apiKey\") VALUES ('org-1', 'My Org', 'my-api-key-001');
INSERT INTO public.\"User\" (id, email, password, \"providerName\", name, timezone)
  VALUES ('user-1', 'admin@example.com', '$HASH', 'LOCAL', 'Admin', 0);
INSERT INTO public.\"UserOrganization\" (id, \"userId\", \"organizationId\", role)
  VALUES ('uo-1', 'user-1', 'org-1', 'SUPERADMIN');
"
```

## CLI Auth

```bash
export POSTIZ_API_URL=http://localhost:4007/api
export POSTIZ_API_KEY=my-api-key-001
postiz auth:status
```

## API Login

The login POST uses `"provider":"LOCAL"` (not `"email"` or `"google"`):

```bash
curl -X POST http://localhost:4007/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"YourPassword!","provider":"LOCAL"}'
# Returns {"login":true} + Set-Cookie: auth=<JWT>
```

## OAuth Credentials Requirement

Each platform needs its own OAuth app credentials registered in docker-compose env.
Empty values cause "Auth provider [name] not found". Register at each platform's
developer portal and set callback URL to:
`http://your-domain:4007/api/integrations/social-connect/[platform-name]`

| Platform | Env vars | Register at |
|----------|----------|-------------|
| X/Twitter | `X_API_KEY`, `X_API_SECRET` | developer.twitter.com |
| LinkedIn | `LINKEDIN_CLIENT_ID`, `LINKEDIN_CLIENT_SECRET` | developers.linkedin.com |
| Facebook | `FACEBOOK_APP_ID`, `FACEBOOK_APP_SECRET` | developers.facebook.com |
| YouTube | `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET` | console.cloud.google.com |
| Reddit | `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` | reddit.com/prefs/apps |
| GitHub | `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | github.com/settings/developers |
| TikTok | `TIKTOK_CLIENT_ID`, `TIKTOK_CLIENT_SECRET` | developers.tiktok.com |
| Discord | `DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET` | discord.com/developers |
| Slack | `SLACK_ID`, `SLACK_SECRET`, `SLACK_SIGNING_SECRET` | api.slack.com/apps |
| Mastodon | `MASTODON_URL`, `MASTODON_CLIENT_ID`, `MASTODON_CLIENT_SECRET` | your-mastodon-instance |
| Threads | `THREADS_APP_ID`, `THREADS_APP_SECRET` | developers.facebook.com |
| Pinterest | `PINTEREST_CLIENT_ID`, `PINTEREST_CLIENT_SECRET` | developers.pinterest.com |

## Browser Session Extraction

When the user has existing social media sessions in Chrome, extract cookies
with `browser-cookie3`:

```python
import browser_cookie3
cj = browser_cookie3.chrome()
for cookie in cj:
    if 'x.com' in cookie.domain and cookie.name in ('auth_token', 'ct0'):
        print(f'{cookie.name}: {cookie.value}')
```

Key cookies per platform:
- **X/Twitter**: `auth_token`, `ct0`, `_twitter_sess`
- **LinkedIn**: `li_at`, `JSESSIONID`
- **Instagram**: `sessionid`, `ds_user_id`
- **GitHub**: `user_session`, `dotcom_user`
- **Reddit**: `reddit_session`
- **YouTube**: uses Google `__Secure-*` cookies

## Self-host vs Paid SaaS (decision guidance)

**Post Bridge (`post-bridge-hq/agent-mode`)** is a paid SaaS ($5/mo add-on) posting to 9
platforms via a `postbridge-cli`. It does the SAME job as your self-hosted Postiz (`:4007`)
+ the `social-skills` cross-post desk clone (`:3456`). **Prefer Postiz** — owned, no
per-month fee, already covers posting/scheduling/media. Only reach for post-bridge if a
specific gap exists. Two patterns it has that `social-skills` does NOT yet have (borrow the
*design*, not the SaaS):
- **Per-platform authoring override** — author a custom caption/title per platform
  (`platform_configurations` JSON map). social-skills only does one-way per-platform
  *validation/transform* today.
- **Analytics read-back schema** — per-platform views/likes/comments/shares
  (`/v1/analytics` + `/v1/post-results`). social-skills has no real metrics pull.

**Agent-Reach (`Panniantong/Agent-Reach`)** is a meta-installer that pulls 8+ upstream CLIs
into `~/.agent-reach/tools/` (twitter-cli, bili-cli, rdt-cli, opencli, yt-dlp, xhs-cli,
xiaohongshu-mcp, linkedin-scraper-mcp, xiaoyuzhou transcript). It is **redundant** with
your stack for:
- Posting/scheduling → Postiz self-host + agent-media CLI (you own it)
- YouTube transcript/search → yt-empire + yt-dlp (you own it)
- Twitter search/read → x-cli / xurl CLI (you own it)
- Web scraping → cloakbrowser / patchright (you prefer these over playwright)

The **only novel capability** in Agent-Reach you don't have is **OpenCLI** — authenticated
browser sessions for Facebook, Instagram, Reddit, Xueqiu, and 小红书 via the user's own
Chrome profile (no API keys, no SaaS). Postiz uses official APIs (rate-limited,
review-gated); OpenCLI rides the user's logged-in Chrome session. If you hit a platform
Postiz can't reach (FB Groups deep read, Reddit search, XHS search), install only
`opencli` directly:

```bash
pipx install opencli
# 1. Add OpenCLI Chrome extension (manual, 30s)
# 2. Log into fb.com / ig.com / reddit.com / xueqiu.com / xhs.com in Chrome
# 3. opencli doctor  # should show "Extension: connected"
# 4. opencli facebook search "query" -f yaml
#    opencli instagram profile nasa -f yaml
#    opencli reddit search "query" -f yaml
```

Everything else in Agent-Reach is either redundant with your stack or a manual-auth tool
that doesn't fit "unattended autonomous."

Other commercial cross-post tools (Buffer, Hootsuite, Postiz cloud) are likewise redundant
with a self-hosted Postiz unless you need hosted uptime you don't want to run yourself.

## Pitfalls

- LOCAL provider name is `"LOCAL"` in the POST body, not `"email"` or `"password"`
- The docker image has NO EmailProvider compiled in — it only has Google, GitHub, Farcaster, Wallet, Generic OAuth
- All OAuth client credentials default to `''` — you must register apps per platform
- The CLI OAuth flow defaults to `cli-auth.postiz.com` (hosted cloud) — for self-hosted use `POSTIZ_API_KEY` + `POSTIZ_API_URL`
- Postgres container uses `postiz-user` / `postiz-password` with database `postiz-db-local`
- Temporal stack is required (Postiz uses Temporal for background workflows) — included in docker-compose
- Postiz uses nginx internally on port 5000, exposed as 4007 on host
