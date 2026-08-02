---
name: self-hosted-saas-deployment
description: Deploy, configure, and authenticate against self-hosted open-source SaaS tools via Docker Compose. Covers the gotcha of cloud-default auth in open-source CLIs, database seeding for first-user creation, and CLI/API key configuration against local instances.
---

## Gotcha: Cloud-default auth in open-source CLIs

Many open-source CLI tools (e.g. Postiz, Supabase, N8N) default their `auth:login` / OAuth flow to a PAID cloud backend. The code is free, but the default endpoint costs money.

**Always check before running `auth:login`:** look for a `POSTIZ_API_URL` or similar env var. If the CLI auths to a `.com` domain, it's hitting their cloud. Set the env var to your self-hosted URL before authenticating.

The software is genuinely open-source — you just need to self-host the backend and point the CLI at it.

## General Workflow

```
1. docker compose up -d (full stack: app, postgres, redis, workers)
2. Wait for health checks (30-120s)
3. Create initial user + organization directly in database
4. Set API key on the organization record
5. export TOOL_API_URL=http://localhost:PORT/api
6. export TOOL_API_KEY=your-key
7. Verify with tool auth:status
```

## Database Seeding Pattern

The docker images of these tools often compile only social auth providers (Google, GitHub, etc.) and omit email/password. To create your first user without external OAuth:

```bash
# 1. Check the Prisma schema for provider enum (common values: LOCAL, GITHUB, GOOGLE, etc.)
# 2. Insert organization with apiKey
# 3. Insert user with bcrypt-hashed password and LOCAL providerName
# 4. Link via join table

# Hash password inside the app container (has bcrypt available)
HASH=$(docker exec <container> node -e "const bcrypt = require('bcrypt'); console.log(bcrypt.hashSync('YourPassword!', 10));")
```

Login endpoint typically uses `provider: "LOCAL"` not `provider: "email"`.

## Pitfalls

- **JWT_SECRET** must be a random string. Generate with `openssl rand -hex 32`. Never use a default.
- **IS_GENERAL=true** (or similar flag) enables free/open-source mode on some tools — look for it in the docker-compose env vars.
- **First boot** takes time. The container starts nginx before the backend is ready. Watch `pm2 status` inside the container to know when backend/frontend/orchestrator are all online.
- **API keys** are typically on the Organization model, not the User model. Key rotation endpoint is usually in Settings → Developer.
- **Email sending** often uses a no-op EmptyProvider in self-hosted mode. Logs replace inboxes.
- **Social OAuth requires your own developer credentials.** self-hosted SaaS tools often leave OAuth app credentials (client ID/secret) empty in docker-compose env vars. The "Add Channel" / "Connect" UI button appears but does nothing because Postiz has no credentials to initiate OAuth. You must register your own OAuth apps on each platform's developer portal with callback URLs pointing to your self-hosted instance. The OAuth flow is not proxied through the vendor's cloud.
