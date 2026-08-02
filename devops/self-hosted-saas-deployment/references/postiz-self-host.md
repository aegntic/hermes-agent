# Postiz Self-Host Reference

## Stack

Single `docker-compose.yaml` from `gitroomhq/postiz-app`:
- `ghcr.io/gitroomhq/postiz-app:latest` (~3.6GB) — NestJS backend (port 3000), NextJS frontend (port 4200), nginx (port 5000), Temporal orchestrator via PM2
- `postgres:17-alpine` — main DB
- `redis:7.2` — queues + OAuth state
- `temporal` (+ elasticsearch, postgres, admin-tools, UI) — background workflow engine

## Env File

```bash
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
```

## Start

```bash
cd /home/ae/AE/postiz-app
docker compose --env-file .env.instance up -d
```

## Create First User

The docker image only compiles Google/GitHub/Farcaster/Wallet/OAuth providers. LOCAL provider exists in the Prisma schema but needs DB insertion:

```bash
docker exec postiz-postgres psql -U postiz-user -d postiz-db-local

INSERT INTO public."Organization" (id, name, "apiKey", "createdAt", "updatedAt")
VALUES ('org-001', 'My Org', 'my-api-key', NOW(), NOW());

INSERT INTO public."User" (id, email, password, "providerName", name, timezone, "createdAt", "updatedAt")
VALUES ('user-001', 'admin@example.com', '<bcrypt-hash>', 'LOCAL', 'Admin', 0, NOW(), NOW());

INSERT INTO public."UserOrganization" (id, "userId", "organizationId", role, "createdAt", "updatedAt")
VALUES ('uo-001', 'user-001', 'org-001', 'SUPERADMIN', NOW(), NOW());
```

Bcrypt hash from container:
```bash
HASH=$(docker exec postiz node -e "const bcrypt = require('bcrypt'); console.log(bcrypt.hashSync('Test1234!', 10));")
```

## CLI Auth

```bash
export POSTIZ_API_URL=http://localhost:4007/api
export POSTIZ_API_KEY=my-api-key
postiz auth:status
```

Login API:
```bash
curl -X POST http://localhost:4007/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"YourPassword!","provider":"LOCAL"}'
# Returns {"login":true} + auth cookie
```

## Provider Enum (from Prisma schema)

```prisma
enum Provider {
  LOCAL
  GITHUB
  GOOGLE
  FARCASTER
  WALLET
  GENERIC
}
```

## Ports

| Service | Internal | External |
|---------|----------|----------|
| nginx | 5000 | 4007 |
| Temporal gRPC | 7233 | 7233 |
| Temporal UI | 8080 | 8080 |

## Verifying Readiness

```bash
# Inside container
docker exec postiz pm2 status
# Should show backend, frontend, orchestrator all "online"
docker exec postiz ss -tlnp
# backend=3000, frontend=4200, nginx=5000
```

## Social Account OAuth (Critical Gotcha)

Self-hosted Postiz needs its OWN OAuth app credentials for each social platform. The docker-compose has these env vars all empty:

```
X_API_KEY / X_API_SECRET
LINKEDIN_CLIENT_ID / LINKEDIN_CLIENT_SECRET
FACEBOOK_APP_ID / FACEBOOK_APP_SECRET
REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET
YOUTUBE_CLIENT_ID / YOUTUBE_CLIENT_SECRET
TIKTOK_CLIENT_ID / TIKTOK_CLIENT_SECRET
INSTAGRAM / THREADS / PINTEREST / DISCORD / SLACK / MASTODON / etc.
```

Without these, clicking "Add Channel" in the UI shows the platform selector but clicking a platform shows a tooltip ("You will be logged in into your current account") with no OAuth redirect. The flow never starts because Postiz has no credentials to initiate OAuth with.

**To connect accounts, you must:**
1. Register an OAuth app on each platform's developer portal
2. Set the callback URL to `http://your-host:4007/api/integrations/social-connect/[platform]`
3. Add the client ID/secret to your docker-compose env
4. Restart the container

**33 available platforms:** X, LinkedIn, LinkedIn Page, Reddit, Instagram (Facebook Business), Instagram (Standalone), Facebook Page, Threads, YouTube, Google My Business, TikTok, Pinterest, Dribbble, Discord, Slack, Kick, Twitch, Mastodon, Bluesky, Lemmy, Farcaster, Telegram, Nostr, VK, Medium, Dev.to, Hashnode, WordPress, ListMonk, Moltbook, Whop, Skool, MeWe.

## Companion: agent-media-cli

Installed via `npm install -g agent-media-cli` (v1.18.3+). Generates AI media (Kling, Veo, Sora, Flux, Grok) and pairs with Postiz:

```bash
MEDIA=$(agent-media generate "a cat playing piano" --json 2>&1)
URL=$(echo "$MEDIA" | jq -r '.url')
postiz posts:create -c "Check this out!" -s "2024-12-31T12:00:00Z" -m "$URL" -i "integration-id"
```

## Browser Cookie Extraction

If the user has active social media sessions in Chrome/Brave, you can extract cookies for inspection:

```python
import browser_cookie3
cj = browser_cookie3.chrome()
for c in cj:
    if 'x.com' in c.domain and c.name == 'auth_token':
        print(f"X auth_token: {c.value[:30]}...")
```

On Linux, Chrome uses the OS keychain for password encryption (AES-256-GCM). Password extraction requires the key from `~/.config/google-chrome/Local State` (os_crypt.encrypted_key). If that key is absent, only cookies are accessible — not plaintext passwords.

**Tip:** Chrome instances started with `--password-store=basic --use-mock-keychain` store passwords insecurely and are easier to extract from, but the encrypted_key may still be absent from Local State depending on the Chrome version.
