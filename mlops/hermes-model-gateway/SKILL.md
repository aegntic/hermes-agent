---
name: hermes-model-gateway
description: "Connect Hermes Agent to an external OpenAI-compatible model gateway (OmniRoute, LiteLLM, self-hosted routers, any /v1/chat/completions endpoint). Custom-provider config recipe, per-gateway gotchas, and the mandatory verify-before-done check."
version: 1.0.0
author: ae
license: MIT
metadata:
  hermes:
    tags: [hermes, provider, model, gateway, openai-compatible, omniroute]
---

# Hermes Model Gateway

Wire Hermes to an external OpenAI-compatible inference gateway instead of a
native provider. Hermes speaks the OpenAI `/v1/chat/completions` shape, so any
gateway that exposes that endpoint works as a custom provider.

## When to use
- User installs/asks about a model router or AI gateway (OmniRoute, LiteLLM,
  self-hosted vLLM behind a proxy, etc.) and wants Hermes to route through it.
- User says "use provider X via gateway Y", "point Hermes at <endpoint>",
  "can Hermes use <router>".
- The generic `hermes-agent` skill covers native provider setup; this skill
  covers the *gateway/custom-endpoint* path and per-gateway quirks.

## Config recipe (custom OpenAI-compatible endpoint)
Set these under `model:` in `~/.hermes/config.yaml`:

```yaml
model:
  default: <any model the gateway can route to>   # e.g. anthropic/claude-sonnet-4
  provider: custom
  base_url: http://127.0.0.1:<PORT>/v1            # MUST end in /v1
  api_key: <gateway-key-or-any-nonempty-string>   # OmniRoute keys live in its own UI
```

Apply either way:
- interactive: `hermes model` → pick "custom" / set base_url
- direct: `hermes config set model.base_url http://127.0.0.1:20128/v1`
  then `hermes config set model.provider custom`

**New session required** for it to take effect — `/reset` or relaunch. Config
is read once at startup (prompt-caching rule). Same as any model/provider swap.

## Mandatory verification (do not skip — claim "done" only after this)
1. Gateway up? `curl -s http://127.0.0.1:<PORT>/v1/chat/completions -H "Content-Type: application/json" -d '{"model":"<m>","messages":[{"role":"user","content":"hi"}]}'` → expect a normal chat completion JSON, not a 400/503.
2. Hermes through it: `hermes chat -q "say hi"` in a fresh session → real response, not a connection error.
Only after both pass is the integration real. A started gateway + edited config
is NOT proof of working routing.

## Gotchas
- `base_url` must include `/v1`. Hermes appends `/chat/completions` to it.
  Omitting `/v1` → 404.
- Gateway may need first-run provisioning (admin password / API key in its UI)
  before it serves requests. Edited config + running process ≠ live endpoint.
- A gateway's own *CLI admin subcommands* (memory/skills/audit/oauth/eval, etc.)
  are a separate management surface — they do NOT integrate into Hermes. Only
  the inference endpoint does. Don't promise "Hermes can now use OmniRoute's
  skills" — it can only route model calls.
- Provider key scoping: Hermes sends its `api_key`; the gateway maps it to
  upstream providers on its side. Keep gateway keys out of Hermes `.env`'s
  native-provider vars.

## Why not just use a native provider?
OpenRouter/Anthropic etc. are zero-extra-process. A gateway earns its place
only when you want what the native path lacks: free-tier aggregation, token
compression (RTK/Caveman), auto-fallback across 100s of providers, or a single
endpoint shared by Claude Code + Hermes + Cursor. Otherwise the lazier path is
`OPENROUTER_API_KEY` directly in Hermes. Say so when the user reaches for a
gateway without that need.

## Reference: known gateways
See `references/omniroute.md` for the OmniRoute-specifics verified this session
(npm pkg identity, default port, endpoint path, UI-provisioning note).
