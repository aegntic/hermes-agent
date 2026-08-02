# G2 Loop Evidence — 2026-07-02 03:00+10 run

Context: cron `group2_loop` executed at 2026-07-02T03:00+10, workdir `/home/ae/AE`, loaded skills `caveman` + `mcp-builder`.

## State snapshot

- `hermes cron list`: 7 active jobs, `group2_loop` last run 01:01 ok, next 04:00.
- `gbrain --version`: `gbrain 0.18.2`
- `gbrain sync --skip-failed`: aborts immediately with PGLite WASM runtime error.
- `gbrain doctor`: partial report, connection OK, 51 unacknowledged sync failures, 44096 missing embeddings, health score 65/100.
- `gbrain list`: same PGLite WASM crash.

## gbrain PGLite WASM confirmation

Error text:

```text
PGLite failed to initialize its WASM runtime.
  This is most commonly the macOS 26.3 WASM bug: https://github.com/garrytan/gbrain/issues/223
  Run `gbrain doctor` for a full diagnosis.
  Original error: Aborted(). Build with -sASSERTIONS for more info.
```

Key observations from this run:

- `gbrain --version` works (does not init PGLite).
- `gbrain sync --skip-failed` does NOT skip the failure; it aborts before reaching the sync logic.
- `gbrain doctor` returns a partial report, but any operation that initializes PGLite fails.
- `gbrain-obsidian-sync --watch` process still alive and `gbrain embed --stale` still running (high RSS), so do not conflate "watcher alive" with "CLI functional".

## Indexer

Command run:

```bash
cd /home/ae/AE/03_Vault/obsidian-indexer
python -m src.indexer
```

Result: exits 0, no console output. DB mtime updated from previous run (Jul 01 21:01 → Jul 01 19:03, depending on prior state).

DB path: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db`.

## Service status

- `ss -tlnp`: no gbrain listener.
- `ps aux`: one `gbrain-obsidian-sync --watch --interval 300` process alive; one `gbrain embed --stale` running.
- No `rektdexter`/`soldexter` processes.

## MCP-builder pivot

- Prior-art paths checked:
  - `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py` — exists
  - `/home/ae/AE/03_Vault/odysseus/mcp_manager.py` — not at repo root; exists at `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py`
- No new scaffolding was needed; the paths were verified for future pivot.

## Git state

`/home/ae/AE`: `.gitignore` modified, not committed.
`/home/ae/AE/03_Vault/obsidian-indexer`: multiple unstaged changes in `__pycache__`, `config/prices.json`, `landing/index.html`, and `src/auto_sov_ops/content_scheduler.py`.

## Takeaways from this run

1. When PGLite WASM is broken, `gbrain sync --skip-failed` and `gbrain list` both abort with the same error; `gbrain doctor` may still return a partial filesystem-level report.
2. The correct fallback is to report "gbrain PGLite WASM = systemic blocker" and continue the rest of the loop without gbrain.
3. The obsidian-indexer entry point in this environment is `python -m src.indexer`; silent success is expected. Verify via DB mtime.
4. The MCP-builder pivot should stop after one probe and verify local prior-art paths; the canonical manager is under `odysseus/src/mcp_manager.py`, not repo root.