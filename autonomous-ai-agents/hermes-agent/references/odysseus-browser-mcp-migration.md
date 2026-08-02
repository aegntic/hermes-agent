# Odysseus Browser MCP Migration: Playwright → Patchright

## Context
Odysseus registers browser automation through bundled MCP presets. When migrating to `github.com/aegntic/patchright`, three layers must stay aligned.

## Verified command form
```
npx -y @patchright/mcp@latest --headless --caps vision
```

## Files typically touched
- `src/builtin_mcp.py` — `_BUILTIN_NPX_SERVERS["builtin_browser"]`
- `src/mcp_manager.py` — connection-error message string + install hint
- `static/js/admin.js` — admin preset table entry
- `tests/test_mcp_manager.py` — assertions over the error message/args
- `README.md` — install snippet and any paragraph naming `@playwright/mcp`

## Common miss
Frontend preset often stays on `@playwright/mcp@latest` after all backend references are swapped. Search includes `static/js/admin.js`.

## Pitfall
Running import checks with system `python3` rather than the repo venv will falsely report missing `mcp` even when `requirements.txt` includes it. Use the venv Python when validating MCP server imports.
