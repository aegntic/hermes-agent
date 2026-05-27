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

```python
from skills.model_resolver import get_latest_models, resolve_model

latest = get_latest_models()
claude_latest = resolve_model("claude")
gemini_flash = resolve_model("gemini-3.5-flash")
```

This skill should be loaded in every session where model awareness matters (`hermes -s model-resolver` or via `/skill model-resolver`).

## Implementation Notes

The resolver always hits `https://openrouter.ai/api/v1/models` at runtime so it stays current without manual updates. It normalizes the "created" timestamp and surfaces clear "latest" aliases where OpenRouter provides them (`~anthropic/claude-sonnet-latest`, etc.).

Created: 2026-05-23 at user request to eliminate stale model knowledge.