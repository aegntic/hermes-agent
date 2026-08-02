---
name: model-resolver
description: "Always-current model intelligence. Fetches live model list from OpenRouter and provides reliable latest-model resolution across providers."
version: 1.0.0
author: Hermes (user-requested)
---

# Model Resolver

Provides up-to-date model information and canonical "latest" resolution using OpenRouter's live model registry.

## Core Functions

### get_latest_models()
Fetches the current OpenRouter model list and returns structured data for the newest flagships.

### resolve_model(provider_or_alias)
Returns the best current model ID for a given provider or common alias (e.g. "claude", "gemini-flash", "grok").

### get_model_families()
Returns grouped latest models by family (Anthropic, Google, xAI, etc.).

## Usage

Run directly from a session using the bundled script.

```bash
python3 /home/ae/.hermes/skills/hermes-agent/model-resolver/scripts/model_resolver.py
```

The script also exposes Python APIs:

```python
import sys, os
sys.path.insert(0, '/home/ae/.hermes/skills/hermes-agent/model-resolver/scripts')
from model_resolver import get_latest_models, resolve_model, print_latest_models
latest = get_latest_models()
print_latest_models(15)
```

This skill should be loaded in every session where model awareness matters (`hermes -s model-resolver` or via `/skill model-resolver`).

## Implementation Notes

The resolver always hits `https://openrouter.ai/api/v1/models` at runtime so it stays current without manual updates. It normalizes the "created" timestamp and surfaces clear "latest" aliases where OpenRouter provides them (`~anthropic/claude-sonnet-latest`, etc.).

Created: 2026-05-23 at user request to eliminate stale model knowledge.

### xAI / Grok Notes (2026-07-11)

- **grok-4.5** (`x-ai/grok-4.5` on OpenRouter) is the current flagship, released 2026-07-08
- **SuperGrok subscription** uses `xai-oauth` provider in Hermes (OAuth device code flow), not API key
- Hermes provider alias: `xai-oauth` (display: "xAI Grok OAuth (SuperGrok / Premium+)")
- Config for SuperGrok:
  ```yaml
  model:
    default: grok-4.5
    provider: xai-oauth
    base_url: https://api.x.ai/v1
  ```
- OpenRouter also serves grok-4.5 via `x-ai/grok-4.5` and `~x-ai/grok-latest` (shadow model)
- xAI API key method (`provider: xai`) hit 403 "monthly spending limit" — OAuth path recommended for SuperGrok users

### Refreshing model lists for ALL providers (2026-07-17)

`hermes model --refresh` only wipes the picker cache — it cannot run non-interactively (`Error: requires an interactive terminal`). To actually re-fetch every provider's live `/v1/models`, call the library directly:

```python
import sys; sys.path.insert(0, "/home/ae/.hermes/hermes-agent")
from hermes_cli.models import cached_provider_model_ids, CANONICAL_PROVIDERS
for p in CANONICAL_PROVIDERS:
    ids = cached_provider_model_ids(p.slug, force_refresh=True)
    print(f"  {p.slug:22s} {len(ids):4d} models")
```

This writes fresh entries (with `_credential_fingerprint` so creds rotation invalidates correctly) to `~/.hermes/provider_models_cache.json`. TTL is 1h. Providers with no creds (`lmstudio`, `vertex`, `azure-foundry`, `qwen-oauth`, `custom`) return 0 — that's expected, not a failure.

Pitfall: `fetch_openrouter_models()` returns `list[tuple[(id, label)]]`, not a list of dicts. For pricing data use `fetch_models_with_pricing(force_refresh=True)` which returns `{id: {prompt, completion, input_cache_read, ...}}`.

### Kimi K3 (2026-07-17)

`moonshotai/kimi-k3` is live on three providers (shadow: `~moonshotai/kimi-latest`):

| Provider | Model ID | Notes |
|---|---|---|
| openrouter | `moonshotai/kimi-k3` | $3/M in, $15/M out, $0.30/M cache read, 1M ctx |
| nous | `moonshotai/kimi-k3` | portal |
| opencode-go | `kimi-k3` | bare slug |

Kimi K2 family (older): k2, k2-0905, k2-thinking, k2.5, k2.6, k2.7-code — widely available across nous, openrouter, huggingface, ollama-cloud, alibaba, deepinfra, copilot, fireworks, kimi-coding(-cn), opencode-zen, opencode-go, nvidia, gmi, kilocode. K2.6 is the multimodal workhorse; k2.7-code is the coding-focused variant (stronger on long-horizon repo work, less overthinking).

To switch: `hermes config set model moonshotai/kimi-k3 --provider openrouter`.

### Multi-provider cross-search pattern

When asked "is model X available?", do not just hit OpenRouter. Loop `cached_provider_model_ids(slug)` across `CANONICAL_PROVIDERS` and grep. Many models surface on provider-specific aggregators (kilocode, opencode-zen, opencode-go, alibaba, deepinfra) that OR doesn't list, and vice versa. kimi-k3 is a clean example: it appears on nous and opencode-go but OR is the only path with current pricing.