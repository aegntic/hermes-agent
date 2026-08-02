---
name: hermes-g2-curator
description: Run the Hermes G2 cron curator/monitor cycle (sync, vault indexer, pane monitoring, gbrain health, MCP-builder pivot). Emits the canonical RINGMASTER REPORT. Use when user invokes CAVEMAN MODE ON for group2, curator, or monitoring tasks.
---

# Hermes G2 Curator Monitor Cycle

Runs the recurring `group2_loop` cron job: gbrain sync → obsidian-indexer → monitor 3-4-5 → gbrain health → MCP-builder activation → RINGMASTER REPORT.

## Trigger

- User says: `CAVEMAN MODE ON` + `group2` / `curator` / `monitor` / `sync/indexer/monitor/mcp-builder`
- Cron job `group2_loop` fires with skills `caveman, mcp-builder`

## Steps

1. **gbrain sync**
   - `gbrain sync --once --skip-failed`
   - If CLI missing: skip, note gap, move on.
   - If PGLite WASM crash: report "gbrain PGLite WASM = systemic blocker" and stop gbrain steps.
   - Verify with `gbrain doctor` (do not trust `Already up to date` alone).
   - If `gbrain timeline-add` is needed, use date format `YYYY-MM-DD` (e.g. `$(date +%F)`); ISO 8601 timestamps with timezone are rejected.

2. **Vault indexer**
   - `cd /home/ae/AE/03_Vault/obsidian-indexer`
   - `python -m src.indexer --once`
   - Note: ignore chardet/encoding warnings; they are normal. Entry point is `src.indexer` module, NOT `ObsidianIndexer` class or `src.cli`.
   - DB freshness: `ls -la config/auto-sov-ops.db` (main) and `.indexer-out/index.db` + `.indexer-out/reasoningbank.db` (indexer output).

3. **Monitor panes 3-4-5**
   - `tmux ls` → if no session, report no active panes. Active session typically `grok`.
   - Check `/home/ae/alpha-logs/` for pane dirs: `0-REKT-DCF`, `1-ALPHA-EXITS`, `2-SOLDEXTER`, `3-ALPHA-EXEC`, `4-ALPHA-PORTFOLIO`, `5-ALPHA-PUBLIC`.
   - Each has `monitor.log`, `work-complete.log`, `raw-capture.log`, `hermes.log`.

4. **gbrain health checks**
   - `gbrain doctor`
   - `ss -tlnp | grep gbrain` for listening sockets
   - If `gbrain serve` process exists but no socket bound → zombie, kill/restart or report.
   - If gbrain `list` returns nested `gbrain/` prefix corruption → note as stable path corruption, use `sed 's/gbrain\///g'` if reading slugs.
   - Check `gbrain-obsidian-sync` watcher: `ps aux | grep gbrain-obsidian-sync`, tail `/home/ae/.gstack/gbrain-obsidian-sync.log`. Runs every 300s.

5. **MCP-builder pivot**
   - Short rate-limit; do not probe gbrain MCP in a loop.
   - Target scaffolds: `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py` and `vault_indexer_server.py` (not `vault_tools.py`).
   - Existing tools: `hermes_health`, `hermes_service_status`, `hermes_recent_logs`, `hermes_list_pages`, `hermes_read_page`, `hermes_indexer_status`, `vault_indexer_health`, `vault_indexer_list`, `vault_indexer_get`, `vault_indexer_search`, `vault_indexer_logs`.
   - `hermes_server.py` has built-in `_gbrain_pg_lite_broken()` detection.
   - `mcp_manager.py` probes both servers via stdio client.
   - Syntax check: `python -m py_compile hermes_server.py vault_indexer_server.py mcp_manager.py`.
   - Probe via `mcp_manager_probe.py` pattern.
   - See `references/g2-curator-monitor-cycle.md` for exact command snippets and report template.

6. **Cron job status**
   - `hermes cron list` shows all jobs with job IDs.
   - `hermes cron status <job_id>` (not execution ID) shows job details and last run.

7. **Emit report**
   - Start with exactly:
     `RINGMASTER REPORT HERMES-G2 delta block with the evidence now:`
   - Telemetry block:
     `[curl]` OK/NO status explanation
     `[tasking]` env-derived subtype / intent
     `[model]` model id or n/a
     `[token]` snapshot / count / source or none fresh
   - Then delta bullets and next steps.
   - Never finish with an empty response after tool calls.

## Pitfalls

- gbrain `sync --skip-failed` exits 1 with PGLite WASM crash when runtime broken (does not just say "Already up to date"); always run `doctor` to cross-check.
- `gbrain serve` in cron exits 99 without a stdio consumer; this is expected, not a crash.
- `gbrain list` can hang when `gbrain embed --stale` is running; use short `timeout`.
- Indexer output path default vs `config/` can be confusing; pass `--output` explicitly.
- Indexer entry point is `python -m src.indexer` (or `src.indexer --once`), NOT `src.cli index` or `ObsidianIndexer` class.
- MCP `.mcp.json` registration must use absolute paths and the correct Python interpreter.
- Gateway runs on port 8644, not 8080.
- gbrain PGLite WASM crash (garrytan/gbrain#223) blocks ALL CLI operations — when hit, no gbrain ops possible, report and move on.
- `gbrain-obsidian-sync` watcher may complete cycles and write logs even when gbrain CLI is broken — check both independently.
- `hermes cron status` takes a job ID (from `hermes cron list`), not an execution ID.
- Monitor pane logs are under `/home/ae/alpha-logs/` not `/home/ae/AE/logs/`.
- The odysseus scaffold uses `vault_indexer_server.py` (SQLite direct) not `vault_tools.py`; tools already implemented.
- `hermes_server.py` has built-in `_gbrain_pg_lite_broken()` detection that returns empty/error for gbrain-backed tools when PGLite is broken.
- **Sync may be unavailable for account** — `hermes sync now` returns "not enabled for your account yet"; gate behind account status check.
- **Monitoring stack unconfigured by default** — gateway health export disabled, OTLP endpoint not set, OTel SDK not installed (`hermes-agent[otlp]` extra). Enable for production observability.
- **Curator runs prune-only by default** — `hermes curator run` without `--consolidate` marks stale but skips LLM merge pass. Set `curator.consolidate: true` or pass `--consolidate` for full consolidation.
- `gbrain doctor` shows resolver_health warning when skills directory missing; connection warning when DB unreachable (filesystem checks only).
- `gbrain list --limit 1` also fails with PGLite error; confirms `_gbrain_pg_lite_broken()` detection works for tool guards.
- Indexer main DB `config/auto-sov-ops.db` can be weeks stale while watcher cycles clean; verify mtime, not just watcher log.
- `hermes cron status` does not accept job ID as positional arg; use `hermes cron list` then check output for status inline.
- Monitor pane logs under `/home/ae/alpha-logs/` may be stale (no recent writes); check mtime before assuming active.
- `mcp_manager.py` probes both odysseus servers via stdio client; all tools discovered when servers healthy.
- **hermes_server.py tool count**: 7 tools (hermes_health, hermes_service_status, hermes_recent_logs, hermes_list_pages, hermes_read_page, hermes_indexer_status, plus _gbrain_pg_lite_broken guard). Previous runs undercounted.
- **Indexer dual-DB pattern**: `.indexer-out/index.db` + `reasoningbank.db` updated by watcher/indexer; main `config/auto-sov-ops.db` requires gbrain sync. Verify mtime on both locations.
- **Monitor panes**: logs under `/home/ae/alpha-logs/` may be stale (no recent writes); check mtime before assuming active. Panes 3-4-5 dormant since Jun 2 in this environment.
- **Cron health tool**: `hermes_cron_health` exposes full system observability via MCP (jobs, schedules, status, version, config).

## Verification

After touching the MCP server, run:
```bash
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py
```

## References

- `references/g2-curator-monitor-cycle.md` — command snippets, report template, known blockers from 2026-07-02 run.
- `references/g2-curator-2026-08-01.md` — 2026-08-01 run evidence and delta.
- `references/g2-curator-2026-08-02.md` — 2026-08-02 run evidence and delta (gbrain PGLite blocker confirmed, MCP stack 3 servers/16 tools healthy, monitor panes stale).
- `references/g2-curator-2026-08-02-run2.md` — 2026-08-02 second run: hermes_cron_server.py added (5 cron tools), PGLite blocker stable, watcher continues, panes inactive.
- `references/g2-curator-2026-08-02-run3.md` — 2026-08-02 third run: tool counts confirmed (7+5+5=17), watcher PGLite error explicit, indexer dual-DB pattern confirmed, panes dormant 60+ days, cron health tool exposes full observability.
