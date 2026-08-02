---
name: agent-credential-handoff
description: Secure pattern for getting API tokens / secrets from the user into the agent's environment WITHOUT pasting them in chat. Use when a task needs credentials the agent lacks (Cloudflare, Porkbun, cloud providers, deploy keys) and the user will not paste secrets in chat logs.
---

# Agent Credential Handoff

The user will not paste secrets into chat ("im not pasting it in chat logs").
This is a durable preference, not a one-off. Use the file-drop pattern below
so the agent can act on credential-gated tasks while the secret never enters
chat history or the repo.

## The pattern (agent-executable, no secret in chat)

1. **Create the slot** at the repo root (or relevant project dir):

   ```bash
   printf 'CLOUDFLARE_API_TOKEN=\nPORKBUN_API_KEY=\nPORKBUN_SECRET_API_KEY=\n' > .env
   chmod 600 .env
   ```

   Ensure `.env*` is in `.gitignore` (verify with `git check-ignore .env`).
   The file holds only empty `KEY=` placeholders — the agent never writes
   the value, never reads it back, never echoes it.

2. **User fills it** in their own editor (`nano .env`, etc.). Agent's hands
   stay off the values.

3. **Bridge to the command.** Most CLIs read creds from the SHELL env, not
   from `.env` automatically (Next.js dotenv won't bridge `wrangler`/`curl`):
   ```bash
   source .env && npx wrangler whoami && bun run deploy
   ```
   `source` is what makes `.env` visible to the child process.

4. **Verify before paid/destructive action.** After `source`, confirm the
   token works before deploying/DNS-editing:
   ```bash
   curl -s -H "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
     https://api.cloudflare.com/client/v4/user/tokens/verify
   ```
   or `npx wrangler whoami`.

## Pitfalls (embedded from real failures)

- **Agent runtime blocks editing `~/.hermes/config.yaml`** (security-
  sensitive). Any MCP/credential config that lives there (e.g. Cloudflare
  remote MCP servers) must be applied by the USER via `hermes config` or a
  direct edit + Hermes restart. Don't claim you patched it; hand them the
  snippet.
- **Vision/OCR is often unavailable** (no valid image-model key). Do NOT
  promise to "read the token from the screenshot." The user may show a token
  screen; you cannot extract it. Route them to the file-drop pattern instead.
- **Never fabricate a token or claim a deploy/DNS edit succeeded** when no
  credential is present. State the blocker, hand over the exact steps.
- `.env` must be `chmod 600` AND gitignored. If either is missing, fix it
  before telling the user to paste a secret in.

## When to use

Deploy, DNS, API, or auth tasks where the agent lacks the key and the user
has declined to paste it. Pairs with `cloudflare-deploy` (Pages/DNS) and
`domain-name-research` (registrar). The handoff is the same regardless of
which provider.
