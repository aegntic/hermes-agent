---
name: xai-grok-provider-setup
description: "Configure xAI/Grok provider for Hermes Agent — SuperGrok OAuth, API key fallback, model aliases, and troubleshooting."
version: 1.0.0
author: Hermes (agent-created)
---

# xAI / Grok Provider Setup for Hermes Agent

Quick-reference skill for configuring Hermes to use xAI's Grok models, especially with SuperGrok OAuth.

## Quick Setup (SuperGrok OAuth)

```bash
# 1. Set provider and model
hermes config set model.provider xai-oauth
hermes config set model.default grok-4.5
hermes config set model.base_url https://api.x.ai/v1

# 2. Run OAuth flow (opens browser)
hermes login --provider xai-oauth

# 3. Verify
hermes doctor
hermes chat -q "What model are you?"
```

## Quick Setup (API Key Fallback)

```bash
# In ~/.hermes/.env
XAI_API_KEY=xai-...

# Config
hermes config set model.provider xai
hermes config set model.default grok-4.5
hermes config set model.base_url https://api.x.ai/v1
```

## Provider Details

| Provider ID | Transport | Auth | Base URL | Use Case |
|-------------|-----------|------|----------|----------|
| `xai` | codex_responses | API key | https://api.x.ai/v1 | Direct API key |
| `xai-oauth` | codex_responses | OAuth (SuperGrok) | https://api.x.ai/v1 | SuperGrok/Premium+ |

## Model Aliases (normalize_provider)

Input → Canonical:
- `x-ai` → `xai`
- `x.ai` → `xai`
- `grok` → `xai`
- `grok-oauth` → `xai-oauth`
- `x-ai-oauth` → `xai-oauth`
- `xai-grok-oauth` → `xai-oauth`

OpenRouter model IDs: `x-ai/grok-4.5`, `x-ai/grok-4.5-20260708`, `~x-ai/grok-latest`

## Pitfalls

- **Credit limit**: API key approach hits monthly spend cap; OAuth uses subscription
- **Wrong provider**: `x-ai` in config.yaml works but doctor warns "vendor/model slug belongs to aggregator" — use `xai` or `xai-oauth`
- **Interactive only**: `hermes model` and `hermes login` require TTY; use `hermes config set` for automation
- **Model name**: xAI API expects `grok-4.5` (no vendor prefix); OpenRouter expects `x-ai/grok-4.5`

## Verification

```bash
# Health check
hermes doctor

# Live test
hermes chat -q "Say 'grok 4.5 via supergrok works'"

# Model resolver (from model-resolver skill)
cd ~/.hermes/skills/hermes-agent/model-resolver && python3 scripts/model_resolver.py | grep -i grok
```

## References

- `references/xai-grok-supergrok-setup.md` — this file
- `hermes-agent` skill: provider table, CLI reference
- `model-resolver` skill: live model discovery