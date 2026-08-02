---
name: cron-gbrain-monitor
description: Run the Hermes G2 (or G1-style) cron monitor/curator loop across gbrain sync, obsidian-indexer, local service checks, and optional MCP-builder pivot. Produces the RINGMASTER REPORT telemetry block. Use when the user invokes a "group2_loop", CAVEMAN MODE ON + monitor, or any cron task that requires sync → index → gbrain health → MCP scaffold reporting.
---

# Cron GBrain Monitor Loop

Run a repeatable curator cycle for environments that combine a gbrain knowledge base, an obsidian-indexer local DB, and Odysseus MCP servers.

## Trigger

- User says `CAVEMAN MODE ON` with a monitoring/curator/sync/indexer task.
- A cron job named `group2_loop` or similar is active and executes this skill.
- The task requires any of: gbrain sync, indexer stats, service status, gbrain health, MCP-builder scaffold check.

## Output shape

Start every report exactly with:

```
RINGMASTER REPORT HERMES-G2 delta block with the evidence now:
```

For G1-style swarm contexts use:

```
RINGMASTER REPORT HERMES-G1 DELTA
```

Then emit the fixed telemetry block:

```
[curl] NO/OK status explanation
[tasking] env-derived subtype / intent
[model] model id or n/a
[token] snapshot / count / source or none fresh
```

Then the meta summary, then the evidence block.

## Procedure

1. **Env / cron state**
   - `hermes cron list` to confirm the loop job is active and last run was `ok`.
   - `tmux list-sessions` for live pane capture; expect none if running headless cron.
   - `ss -tlnp` + `ps aux` filtered for `gbrain`, `indexer`, `odysseus`, `rektdexter`, `soldexter`.

2. **gbrain sync**
   - `gbrain sync --skip-failed`.
   - Cross-check with `gbrain doctor`.
   - Do NOT trust `Already up to date.` when `doctor` still lists sync failures.

3. **Indexer**
   - Module entry point: `python -m src.cli` from `/home/ae/AE/03_Vault/obsidian-indexer` (confirmed — `src/cli.py` exports `main()`). `python -m src.indexer` does NOT work (no `main` exported).
   - Do NOT try to instantiate a class named `ObsidianIndexer`; it does not exist.
   - Run `python -m src.cli stats` for a cheap freshness check.
   - Full index: `python -m src.cli index --write` (over 86k files takes >300s; wrap with `timeout 180` and target small roots, or accept full re-index may exceed cron budget).
   - Check DB freshness via `ls -la` on the vault-indexer DB: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db` (vault-indexer server reads this). The indexer CLI writes to `.indexer-out/index.db` — both may exist but are distinct.
   - `.indexer-out/` typically empty between runs; ignore.

4. **gbrain health / extract**
   - `gbrain doctor` for connection, schema version, embeddings coverage, sync failures, graph/timeline coverage.
   - Correct extract commands:
     - `gbrain extract links --source db`
     - `gbrain extract timeline --source db`
   - `gbrain timeline-extract` and `gbrain link-extract` do NOT exist.
   - `gbrain extract all --source db` can time out on large brains; prefer separate commands or `--source fs`.

5. **MCP-builder pivot (when activated in monitor context)**
   - Set short rate-limit.
   - Stop gbrain probing loop after one status probe (`gbrain doctor` + one `gbrain sync --skip-failed`).
   - Prior-art integration paths (confirmed 2026-08-01):
     - `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py`
     - `/home/ae/AE/03_Vault/odysseus/mcp_servers/mcp_manager.py` (integration layer)
     - `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_indexer_server.py`
     - `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_tools.py`
     - `/home/ae/AE/03_Vault/odysseus/mcp_servers/memory_server.py`
     - `/home/ae/AE/03_Vault/odysseus/mcp_servers/rag_server.py`
     - `/home/ae/AE/03_Vault/odysseus/mcp_servers/email_server.py`
     - `/home/ae/AE/03_Vault/odysseus/mcp_servers/image_gen_server.py`
   - `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py` does NOT exist.
   - Verify syntax: `python -m py_compile <file.py>`.
   - If gbrain CLI is missing entirely, treat as missing transport; do one `--once` sync attempt, then fall back to local scaffold path and report the gap.
   - Do not exit until scaffold staged.

6. **Report emission**
   - In cron context the final response is auto-delivered. Do NOT use `send_message`.
   - If there is genuinely nothing to report, emit exactly `[SILENT]`.
   - Always emit at least one non-blank line so the report is delivered.

## Pitfalls
- `gbrain sync --skip-failed` may report "Already up to date." while `doctor` still lists sync failures; if PGLite WASM is broken, it aborts with the same error. Either way, cross-check with `gbrain doctor`.
- **gbrain PGLite WASM crash**: if ALL gbrain CLI operations fail with "PGLite failed to initialize its WASM runtime", report the systemic blocker and stop retrying. The crash was first observed on macOS 26.3 (gbrain issue #223) and confirmed on Linux 6.x kernels (6.17.0-35-generic, 6.17.0-40-generic observed 2026-08-01). `gbrain --version` still works; `gbrain list`, `gbrain serve`, `gbrain sync`, and any PGLite-initializing path crash. `gbrain doctor` may return a partial report. No workaround at the gbrain level; wait for upstream fix or downgrade to a pre-PGLite version.
- **gbrain serve zombies**: `gbrain serve` started in cron/automated context with no stdio consumer prints "Starting GBrain MCP server (stdio)..." then exits code 99 within seconds. This is NOT a crash — it's expected when there's no client. In cron loops, don't treat exit 99 as a failure. `gbrain serve` is only useful when a stdio MCP client is actively consuming it. Check `gbrain doctor` instead for actual DB health.
- **gbrain-obsidian-sync watcher**: the watcher (PID running `gbrain-obsidian-sync --watch --interval 300`, daemon since Jul20 observed 2026-08-01) may still complete cycles and write logs even when the gbrain CLI is broken — don't confuse "sync watcher progressing" with "gbrain CLI functional". Check both independently. Watcher runs independently of CLI PGLite state.
- **Sync feature flag**: `hermes sync status` reports "Sync is not enabled for your account yet" with `"feature_enabled": false` and `"logged_in": true`. This is an account-level setting, not a local config issue. `hermes sync now` returns "sync unavailable: not enabled for your account yet." Proceed without sync when disabled. Curator prune-only pass works independently.
- **Indexer entry point**: the obsidian-indexer uses `python -m src.cli` (confirmed — `src/cli.py` exists with `main()`). Do NOT use `python -m src.indexer` (no `main` exported). Verify freshness via DB mtime (`ls -la .indexer-out/index.db`), not log output. The indexer module entry point is `src.cli`, NOT a class named `ObsidianIndexer` (that name doesn't exist — import fails).
- **Indexer DB path**: Two distinct DBs exist:
  - Indexer CLI output: `/home/ae/AE/03_Vault/obsidian-indexer/.indexer-out/index.db`
  - Vault-indexer server reads: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db`
  Check both; they serve different tools.
- **MCP-builder pivot**: stop gbrain probing after one status probe. Prior-art paths are `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py`, `/home/ae/AE/03_Vault/odysseus/mcp_servers/mcp_manager.py`, and `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_tools.py` (FastMCP server exposing indexer/reasoningbank). `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py` does NOT exist. Verify with `python -m py_compile`.
- **Monitoring status**: `hermes monitoring status` may report gateway health export disabled, OTLP endpoint not configured, OTel SDK not installed (optional extra `hermes-agent[otlp]`). Scope is gateway service health + redacted diagnostics only. No prompts, messages, tool args/results, usage analytics, or traces. When disabled, note in report and proceed.
- **Indexer DB stale**: DB at `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db` may be stale (mtime ~1 month old observed 2026-08-01). Indexer watcher not running; `.indexer-out/` typically empty between runs. Report staleness in evidence block.
- **Curator consolidation**: `hermes curator run` defaults to prune-only (consolidation off). Use `--consolidate` or set `curator.consolidate: true` to enable LLM merge pass.
- **Rektdexter/Soldexter**: check `ps aux | grep -E '(rektdexter|soldexter)'` — if absent, note in report for restart action. soldexter is a subsystem within rektdexter (agent/), not a separate repo.
- **Cron manual trigger**: `hermes cron run <job-id> --accept-hooks` forces a scheduled job to run outside its schedule — useful for testing/debugging.
- **Curator detailed status**: `hermes curator status` returns managed/unmanaged counts, stale/active breakdown, top active/stale skills — richer than `hermes curator run` output.
- **Indexer cheap stats**: `python -m src.cli stats` returns structured output (projects, files, ReasoningBank experiences/patterns/strategies) without full re-index — use for freshness checks.
- **gbrain sync --skip-failed with PGLite broken**: Does NOT "skip failed" — crashes with same WASM error. Must cross-check with `gbrain doctor` for actual health.
- **Monitoring status**: `hermes monitoring status` reports gateway health export, OTLP endpoint, OTel SDK install state — all disabled by default (optional extra `hermes-agent[otlp]`).

## References

- `references/g2-loop-evidence.md` — sample evidence block and command outputs from a real run.
- `references/g2-loop-evidence-2026-07-02.md` — 2026-07-02 run with initial gbrain PGLite WASM detection.
- `references/g2-loop-evidence-2026-08-01.md` — 2026-08-01 run (4 executions) with PGLite WASM blocker, sync disabled, indexer stale, MCP prior art confirmed, rektdexter/soldexter down.
- `references/g2-loop-evidence-2026-08-02.md` — 2026-08-02 run (5th execution, 05:00) with curator stats (105 managed, 37 stale), indexer stats format, cron manual trigger command, monitoring status format, 5th consecutive PGLite WASM confirmation, rektdexter/soldexter persistent down.
- `references/g2-loop-evidence-2026-08-02-1300.md` — 2026-08-02 run (6th execution, 13:00) with curator stats (106 managed, 37 stale), indexer DB mtimes confirmed stale (31-32 days), 6th consecutive PGLite WASM confirmation on 2 kernels, sync persistently disabled, rektdexter/soldexter still down, MCP-builder pivot verified 6th run.
- `references/g2-loop-evidence-2026-08-02-1400.md` — 2026-08-02 run (7th execution, 14:00) with indexer empty run, MCP server probe confirmed 6 tools operational, mcp_manager wiring verified, 7th consecutive PGLite WASM confirmation, rektdexter/soldexter persistent down.
