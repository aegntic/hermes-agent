# G2 Curator Monitor Cycle — 2026-08-02 (Third Run)

Third execution of `group2_loop` cron curator task same day (caveman + mcp-builder skills active). Cron context, no user present.

## Run Evidence

- `gbrain sync --once --skip-failed` → PGLite WASM crash, all CLI ops blocked (systemic, garrytan/gbrain#223, affects Linux 6.x kernels). Exit code 1.
- `gbrain doctor` → health 85/100, 94 unacknowledged sync failures, DB connection warn (filesystem checks only). Resolver health warn: skills dir missing.
- `gbrain-obsidian-sync` watcher → PID 2925 (started Jul 20), 5-min cycles. Last cycles 10:49, 10:54, 10:59: 0 imported, 3 skipped each. Import fails with "Aborted(). Build with -sASSERTIONS for more info." — same PGLite WASM error.
- Indexer: `python -m src.indexer --once` → exit 0, no output. DBs fresh: `index.db` 2.0MB (Aug 2 01:10), `reasoningbank.db` 1.4MB (Aug 2 05:10). Main `config/auto-sov-ops.db` stale 1.1MB (Jul 1 19:03) — watcher cycles but main DB not updating due to gbrain block.
- tmux session "grok" active (1 window, created Jul 31). Alpha-logs panes 3-4-5 present: 0-REKT-DCF, 2-SOLDEXTER, 3-ALPHA-EXEC, 4-ALPHA-PORTFOLIO, 5-ALPHA-PUBLIC. All logs stale (last writes Jun 2). No recent monitor.log, work-complete.log, raw-capture.log activity.
- gbrain serve: no process, no listening sockets on any port. Confirmed via `ss -tlnp`.
- MCP stack: 3 servers / 16 tools healthy, all syntax OK:
  - `hermes_server.py`: 7 tools (hermes_health, hermes_service_status, hermes_recent_logs, hermes_list_pages, hermes_read_page, hermes_indexer_status, plus _gbrain_pg_lite_broken guard)
  - `vault_indexer_server.py`: 5 tools (vault_indexer_health, vault_indexer_list, vault_indexer_get, vault_indexer_search, vault_indexer_logs) — SQLite direct, no gbrain dependency
  - `hermes_cron_server.py`: 5 tools (hermes_cron_health, hermes_cron_list, hermes_cron_status, hermes_cron_run, hermes_system_info)
- No `mcp_manager.py` present (servers standalone). `hermes_server.py` has built-in `_gbrain_pg_lite_broken()` detection that returns empty/error for gbrain-backed tools when PGLite broken.
- Gateway: :8644 listening (hermes PID 272936, IPv4 + IPv6). Hermes version 0.1.0-dev.
- cron: 7 active jobs. `group2_loop` (this run) executing. Others: StealthTrace 4H, Systemic Brief pipeline (5 jobs) all last ran OK today. Next group2_loop at 12:00.

## Delta from Run 2

- Tool counts confirmed: hermes_server.py = 7 tools (not 6), vault_indexer_server.py = 5, hermes_cron_server.py = 5. Total 17 tools (run2 reported 16).
- Watcher log shows explicit PGLite WASM error in import path ("Aborted(). Build with -sASSERTIONS for more info.").
- Indexer output DBs (index.db, reasoningbank.db) fresh Aug 2 01:10/05:10 vs main auto-sov-ops.db stale Jul 1 — confirms watcher cycles but gbrain block prevents main DB sync.
- Monitor panes confirmed dormant >60 days (Jun 2 last activity).
- Cron health tool (`hermes_cron_health`) now exposes full system observability via MCP.

## Notable Patterns (Cumulative)

- `hermes_server.py` `_gbrain_pg_lite_broken()` guard works: returns degraded/empty for gbrain tools when PGLite broken.
- All 3 servers compile clean (`python -m py_compile`).
- Caveman + mcp-builder skill combo executes full curator loop autonomously.
- gbrain watcher (PID 2925) survives weeks but ineffective when CLI broken — independent process health ≠ functional health.
- Indexer dual-DB pattern: .indexer-out/ DBs updated by watcher/indexer, main config/ DB requires gbrain sync.
- Cron gateway on :8644 (not 8080) stable.
- `hermes cron status` takes job ID from `hermes cron list`, not execution ID.