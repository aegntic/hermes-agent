---
name: mcp-external-fallbacks
description: >
  Build MCP servers that stay usable when the external service or CLI they wrap is partially
  or fully broken. Covers detection, graceful degrade payloads, health surfacing, and testing
  when full integration tests are blocked by environment issues.
---

# MCP External-Fallback Patterns

## When to use

Your MCP server calls an external API, database, or CLI. That dependency can fail in ways that a simple health check misses. Rather than crash or return raw stack traces, degrade cleanly.

## Detection

Don't trust `doctor` / `status` / `version` endpoints alone. They often don't exercise the actual failing path.

**Better:** run a cheap, real, read-only operation and inspect the output.

```python
import subprocess

def _external_broken(command: list[str], signature: str) -> bool:
    try:
        result = subprocess.run(
            command,
            capture_output=True, text=True, timeout=30, check=False,
        )
        return signature in (result.stdout + result.stderr)
    except Exception:
        return True
```

Example for gbrain PGLite WASM crash:

```python
_pg_lite_broken = _external_broken(
    ["/home/ae/gbrain/bin/gbrain", "list", "--limit", "1"],
    "PGLite failed to initialize its WASM runtime",
)
```

## Degrade Pattern

1. **Detect at call time** (lazy, not import time).
2. **Return structured fallback payloads** with an `error` field.
3. **Keep list tools returning empty lists**; keep read tools returning a skeleton.
4. **Surface degraded state in a `*_health` tool** so callers can see it.

```python
def _read_page(slug: str) -> dict:
    if _pg_lite_broken:
        return {
            "slug": slug,
            "body": "",
            "error": "gbrain PGLite WASM runtime unavailable",
        }
    ...
```

## Testing

When the project test suite is blocked by pre-existing environment issues, write a targeted smoke test in `/tmp/` or a scratch file:

```python
# /tmp/test_hermes_server_smoke.py
import sys
sys.path.insert(0, "/home/ae/AE/03_Vault/odysseus/mcp_servers")
from hermes_server import _health, _pages_for_request, _read_page

def test_health_reports_degraded():
    h = _health()
    assert "pglite_wasm_broken" in h

def test_pages_fallback():
    assert _pages_for_request(None, None) == []

def test_read_page_fallback():
    result = _read_page("test")
    assert result["body"] == ""
    assert "error" in result
```

Run with `python -m pytest /tmp/test_hermes_server_smoke.py -q`.

## Common Pitfalls

- `doctor`/`status` false negatives: a command may report healthy while the actual read path crashes.
- Missing `tests/__init__.py`: a `conftest.py` that imports `tests._taxonomy` will fail with `ModuleNotFoundError` if the package is not recognized as a package. Add an empty `tests/__init__.py`.
- Full pytest failure does not mean your change broke it. Run targeted smoke tests for the MCP server file first.
- **gbrain serve exits code 99 in cron (no stdio consumer)** — expected behavior, not a crash. Don't treat as failure in automated contexts. Check `gbrain doctor` for actual DB health.
- **Indexer DB mtime is ground truth for freshness** — indexer runs but may not update DB. Check `ls -la config/auto-sov-ops.db` not indexer output.
- **Indexer entry point is `src.indexer` module, NOT `ObsidianIndexer` class** — import fails if you try class-level instantiation.
- **stdio transport requires active consumer** — `gbrain serve` and MCP servers exit quickly without stdio client. In cron, probe via `gbrain doctor` or direct DB/log checks instead.
- **Plain dict input schemas work but lack validation** — consider Pydantic for production servers (see python_mcp_server.md guide).

---

## Reference Files

- [Odyssey MCP Server Patterns](./references/odysseus-mcp-patterns.md) — Real-world example of external-fallback patterns from `/home/ae/AE/03_Vault/odysseus/mcp_servers/` (hermes_server.py, vault_indexer_server.py, mcp_manager.py)
