# xAI / Grok with SuperGrok OAuth Setup

## Provider Configuration

For SuperGrok subscribers, use the OAuth provider `xai-oauth` (not API key):

```bash
hermes config set model.provider xai-oauth
hermes config set model.default grok-4.5
hermes config set model.base_url https://api.x.ai/v1

# Then run OAuth flow (opens browser)
hermes login --provider xai-oauth
```

## Provider Details (from providers.py)

| Provider ID | Transport | Auth Type | Base URL |
|-------------|-----------|-----------|----------|
| `xai` | codex_responses | api_key | https://api.x.ai/v1 |
| `xai-oauth` | codex_responses | oauth_external | https://api.x.ai/v1 |

## Model Aliases

OpenRouter lists the model as `x-ai/grok-4.5` (and dated `x-ai/grok-4.5-20260708`). The xAI API directly uses `grok-4.5`.

The `normalize_provider` function maps:
- `x-ai` → `xai`
- `x.ai` → `xai`
- `grok` → `xai`
- `grok-oauth` → `xai-oauth`
- `x-ai-oauth` → `xai-oauth`
- `xai-grok-oauth` → `xai-oauth`

## Notes

- API key approach (`XAI_API_KEY` in .env) hit credit limit in this session
- SuperGrok requires OAuth flow via `hermes login --provider xai-oauth`
- The `xai-oauth` provider uses `codex_responses` transport (Responses API compatible)
- `hermes doctor` warns if `model.default` uses vendor/model slug with non-aggregator provider — use `grok-4.5` not `x-ai/grok-4.5` when provider is `xai-oauth`