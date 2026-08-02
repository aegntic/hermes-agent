# G2 Curator Monitor Cycle — 2026-08-02 (Second Run)

Second execution of `group2_loop` cron curator task on same day (caveman + mcp-builder skills active).

## Run Evidence

- `gbrain sync --skip-failed` → PGLite WASM crash, all CLI ops blocked (systemic, garrytan/gbrain#223, affects Linux 6.x)
- `gbrain doctor` → health 85/100, 94 sync failures, DB unreachable (filesystem checks only)
- `gbrain-obsidian-sync` watcher → PID 2925 active, 5-min cycles, last cycle 09:59: 0 imported, 3 skipped
- Indexer: `python -m src.indexer --once` → exit 0, no output (DBs fresh)
- Indexer DBs: index.db 2.0MB (3748 files, 6 projects), reasoningbank.db 1.4MB (3748 experiences, 0 patterns, 1 strategy), auto-sov-ops.db stale Jul 1
- tmux session "grok" exists (1 window). Pane dirs 3-4-5 present but logs stale (Jun 2). No recent monitor.log activity
- gbrain serve: no process, no listening socket
- MCP: 3 servers healthy via mcp_manager.py probe:
  - hermes_server.py: 6 tools (hermes_health, hermes_service_status, hermes_recent_logs, hermes_list_pages, hermes_read_page, hermes_indexer_status)
  - vault_indexer_server.py: 5 tools (vault_indexer_health, vault_indexer_list, vault_indexer_get, vault_indexer_search, vault_indexer_logs)
  - hermes_cron_server.py: 5 tools (hermes_cron_health, hermes_cron_list, hermes_cron_status, hermes_cron_run, hermes_system_info)
- All 3 servers syntax OK, probes pass
- Gateway: :8644 OK (webhook platform, PID 272936)
- rektdexter/soldexter: no processes detected
- cron: 7 active jobs. group2_loop last 09:03 OK, currently running (this execution)

## Delta from 2026-08-01

- MCP stack expanded: hermes_cron_server.py added (5 new tools for cron management)
- gbrain PGLite blocker confirmed stable (not intermittent)
- Watcher continues clean cycles despite CLI break
- Monitor panes 3-4-5 remain inactive (no restart since Jun 2)
- Gateway PID stable

## Notable Patterns

- `hermes_server.py` has built-in `_gbrain_pg_lite_broken()` detection that guards gbrain-backed tools
- `mcp_manager.py` successfully probes all 3 servers via stdio client in single run
- Indexer DB freshness: .indexer-out/ DBs updated Jul 2, main auto-sov-ops.db stale Jul 1
- Caveman + mcp-builder skill combo works for automated curator loop