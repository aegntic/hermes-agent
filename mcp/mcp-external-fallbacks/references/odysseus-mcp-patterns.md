# Odyssey MCP Server Patterns — Real-World Reference

Discovered during group2_loop cron monitoring (2026-08-01). Location: `/home/ae/AE/03_Vault/odysseus/mcp_servers/`

This is a live example of the external-fallback patterns documented in this skill.

## Server: hermes_server.py

**Purpose**: Health, service status, logs, gbrain page access, indexer status for Hermes/gbrain monitoring.

**Architecture**:
- MCP SDK `Server` + `stdio_server` transport (lower-level than FastMCP)
- Tools registered via `@app.list_tools()` + `@app.call_tool()` decorators
- Input schemas as plain dicts (not Zod/Pydantic) — works but less validation
- Output: JSON text via `TextContent(type="text", text=json.dumps(payload, indent=2))`

**Key Patterns** (matching this skill's guidance):

### 1. External CLI wrapping with lazy detection
```python
GBRAIN_BIN = Path(os.environ.get("GBRAIN_BIN", "/home/ae/gbrain/bin/gbrain"))

def _run_gbrain(args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [str(GBRAIN_BIN), *args],
        capture_output=True, text=True, timeout=120, check=False,
    )
    if check and result.returncode != 0:
        raise RuntimeError(...)
    return result
```

### 2. Systemic failure detection at call time (lazy, not import time)
```python
def _gbrain_pg_lite_broken() -> bool:
    """Detect the systemic PGLite WASM runtime failure (gbrain issue #223)."""
    try:
        result = subprocess.run(
            [str(GBRAIN_BIN), "list", "--limit", "1"],
            capture_output=True, text=True, timeout=30, check=False,
        )
        return "PGLite failed to initialize its WASM runtime" in (result.stdout + result.stderr)
    except Exception:
        return False
```
All gbrain-dependent tools call `_gbrain_pg_lite_broken()` **at call time** and return degraded responses.

### 3. Structured fallback payloads with error field
```python
def _read_page(slug: str) -> dict[str, Any]:
    if _gbrain_pg_lite_broken():
        return {
            "slug": slug,
            "body": "",
            "error": "gbrain PGLite WASM runtime unavailable",
            "source": str(GBRAIN_BIN),
        }
    result = _run_gbrain(["get", slug])
    return {"slug": slug, "body": result.stdout, "source": str(GBRAIN_BIN)}
```

### 4. List tools return empty lists on degradation
```python
def _pages_for_request(page_type: str | None, tag: str | None) -> list[str]:
    if _gbrain_pg_lite_broken():
        return []  # Empty list instead of crash
    ...
```

### 5. Health tool surfaces degraded state
```python
def _health() -> dict[str, Any]:
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "gbrain_bin": str(GBRAIN_BIN),
        "gbrain_exists": GBRAIN_BIN.exists(),
        "pglite_path": str(GBRAIN_BIN.parent / "pglite.data"),
        "pglite_wasm_broken": _gbrain_pg_lite_broken(),  # Explicit flag for callers
    }
```

**Tools exposed**:
- `hermes_health` — overall health + gbrain binary existence + PGLite status
- `hermes_service_status` — ps aux grep for service keyword
- `hermes_recent_logs` — tail log files (gbrain-status.txt, gbrain-obsidian-sync.log)
- `hermes_list_pages` — gbrain list with type/tag filters (guarded by PGLite check)
- `hermes_read_page` — gbrain get <slug> (guarded)
- `hermes_indexer_status` — reads /home/ae/alpha-logs/gbrain-status.txt

---

## Server: vault_indexer_server.py

**Purpose**: SQLite-backed vault notes (obsidian-indexer DB) — list, get, search, health, logs.

**Architecture**: Same MCP SDK pattern.

**Key Patterns**:

### 1. DB freshness via file stat (ground truth)
```python
def _db_freshness() -> dict[str, Any]:
    if not DB_PATH.exists():
        return {"exists": False, "path": str(DB_PATH)}
    stat = DB_PATH.stat()
    return {
        "exists": True,
        "path": str(DB_PATH),
        "size_bytes": stat.st_size,
        "modified_utc": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
        "age_seconds": int((datetime.now(timezone.utc).timestamp() - stat.st_mtime)),
    }
```
More reliable than querying DB for "last indexed" timestamp. Used in `vault_indexer_health` tool.

### 2. FTS5 search with snippet()
```sql
SELECT slug, title, tags, updated,
       snippet(notes_fts, -1, '', '', '...', 32) as snippet
FROM notes_fts WHERE notes_fts MATCH ? ORDER BY rank LIMIT ?
```

### 3. Raw sqlite3 with row_factory (no ORM)
```python
def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
```

**Tools exposed**:
- `vault_indexer_health` — DB freshness + timestamp
- `vault_indexer_list` — paginated notes with optional tag filter
- `vault_indexer_get` — full note by slug
- `vault_indexer_search` — FTS5 full-text search
- `vault_indexer_logs` — recent indexer log lines

---

## Manager: mcp_manager.py

**Purpose**: Probes servers via stdio ClientSession, logs tool availability.

**Pattern** (useful for smoke testing):
```python
async def _probe_server(command: str, args: list[str], timeout: float = 5.0) -> dict:
    params = StdioServerParameters(command=command, args=args, env=os.environ.copy())
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await asyncio.wait_for(session.initialize(), timeout=timeout)
            result = await session.list_tools()
            tools = [t.name for t in result.tools]
```
Run `python mcp_manager.py` to verify servers expose expected tools before registering with client.

---

## Additional Pitfalls Observed (extend this skill's pitfalls)

1. **gbrain serve exits code 99 in cron (no stdio consumer)** — expected behavior, not a crash. Don't treat as failure in automated contexts. Check `gbrain doctor` for actual DB health.

2. **Indexer DB mtime is ground truth for freshness** — indexer runs but may not update DB. Check `ls -la config/auto-sov-ops.db` not indexer output.

3. **Indexer entry point is `src.indexer` module, NOT `ObsidianIndexer` class** — import fails if you try class-level instantiation.

4. **stdio transport requires active consumer** — `gbrain serve` and MCP servers exit quickly without stdio client. In cron, probe via `gbrain doctor` or direct DB/log checks instead.

5. **Plain dict input schemas work but lack validation** — consider Pydantic for production servers (see python_mcp_server.md guide).

---

## Integration Notes

- Both servers use `mcp.server.stdio.stdio_server` (not FastMCP `@mcp.tool` decorator)
- Tool registration via `@app.list_tools()` / `@app.call_tool()` on `mcp.server.Server` instance
- This is the lower-level MCP SDK pattern vs FastMCP high-level
- Both patterns valid; FastMCP simpler for new servers, SDK pattern for existing codebases
- Manager probes work with either pattern since they speak stdio MCP protocol