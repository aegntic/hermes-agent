---
name: hermes-group-monitoring
description: >
  Class-level skill for persistent Hermes GROUP2 monitoring with meta-delegation loops.
  Explicit runbook: tmux explorers, live-sync, gbrain fallback, odysseus MCP scaffold,
  mandatory G2 RINGMASTER REPORT, and planner dial.
---
## Mission Contract
Input: cron-triggered run or manual group2 loop
Output: working artifacts + required RINGMASTER REPORT HERMES-G2 delta block with evidence
Hard rule: never return empty after tool actions. If a tool step yields nothing, emit a fallback status line before ending. Missing data degrades report content; it never bypasses report delivery.

## Required Skills
- `caveman` (full default; preserve from invocation)
- `mcp-builder` (mcp-builder override applies when mcp-builder is activated in monitor context)

## Workflow (8 Steps)

Pre-flight override check:
- If `mcp-builder` skill is active/caveman invoked in monitor context, apply MCP Builder Override immediately: disable gbrain probing, pivot to local scaffold, and proceed at short rate.

1. Recon environment
- Tmux state + pane discovery
- Pen capture + latest log timestamps

2. Force delegation (steer only; do not block workflow if tmux absent)
- Target panes by role: pane 3=droid/matrix, clique; pane 4=opencode; pane 5=desktop explorer
- Steer format: one concise message, markdown bullet list is fine
- Persistence: `/bg heavy` for grouped background persistence

3. Capture logs + evidence
- Read pane logs / tails newest files

4. Run live-sync once
- Command: `bash /home/ae/alpha-logs/obsidian-sync/live-sync.sh once`
- Capture stdout; expect gbrain timeline feed + vault parallel export
- Treat tail abort as non-fatal per pitfalls
- Hard fallback sequence:
  1) First run captures stdout state lines.
  2) If it ends with a tail/core-dump style abort but still emitted timeline/vault lines, treat those as primary evidence and continue.
  3) Do NOT retry blindly; if retry does not advance, switch to monitoring existing reproduction data under `/home/ae/obsidian-alpha-vault` or `/home/ae/alpha-logs` and record the transition in the report.
  4) For concrete state line patterns, see `references/live-sync-fallback-snippet.md`.

5. Indexer step
- Correct entry point is `python -m src.cli <command>` from `/home/ae/AE/03_Vault/obsidian-indexer` (confirmed — `src/cli.py` exports `main()`). `python -m src.indexer` is NOT the entry point (no `main` exported).
- Useful commands: `python -m src.cli stats`, `python -m src.cli index --write`.
- Indexer `src.cli index --write` over 86k files takes >300s and often times out in cron. Wrap with `timeout 180 ...` and target small roots, or accept that a full re-index may exceed cron budget. `--once` flag does nothing.
- Before assuming the indexer works, probe: `python -m src.cli --help` and `python -m src.cli index --help`.
- If preferred fails or is absent: capture exact error, then create fallback index note file at `$OUT/indexer_fallback_<date -I>.md` with vault path, error summary, and timestamp; never hard-fail the whole run on indexer.
- Indexer encoding warnings on binary files (`.png`, `.kra`, etc.) are normal; ignore.
- Indexer DB paths (two distinct DBs):
  - Indexer CLI output: `/home/ae/AE/03_Vault/obsidian-indexer/.indexer-out/index.db`
  - Vault-indexer server reads: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db`
  Check both; they serve different tools.

6. Gbrain timeline
- Primary: CLI/timeline tool if installed
- Fallback: record for report when CLI absent; do NOT loop probing unreachable MCP

7. Emit mandatory report
- Exact prefix: `RINGMASTER REPORT HERMES-G2 delta block with the evidence now:`
- Fixed telemetry block: curl status, tasking subtype, model id, token snapshot
- Meta summary: cycle count, COORD/peers status, droids active, gbrain/vault state, hygiene
- Evidence block: paths read, pane states, live-sync output snippet, indexer result, deltas for rektdexter/soldexter
- Skill paths created or modified during cycle

8. Planner dial + persistence
- Use `/bg heavy` when continuing beyond report emission
- Update related skills before exit if correction/technique emerged

## Exact Reference Labels
- Group2 prefix: `RINGMASTER REPORT HERMES-G2 delta block with the evidence now:`
- G1 prefix: reserved for cross-swarm GROUP1 contexts; never mix

## MCP Builder Override
When mcp-builder activates during monitor context:
1. Set rate short
2. Disable gbrain MCP probing loop immediately
3. Verify local scaffold state:
   - Server: `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py` (expected)
   - Manager: `/home/ae/AE/03_Vault/odysseus/mcp_servers/mcp_manager.py` (actual probe client; `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py` does NOT exist)
   - If manager exists, note in report: "mcp_manager present at /home/ae/AE/03_Vault/odysseus/mcp_servers/mcp_manager.py"
   - If manager missing, note "manual integration path" and continue to stage/verify scaffold artifact
   - If both exist, treat scaffold as verified present.
4. Do not exit until scaffold staged and verified

## Empty-Response Guard (Hard Rule)
Every cron/monitor/mcp-builder run must end with at least one non-blank status or report line. If a tool action yields empty/absent output, write a single fallback status line such as: `tool X returned no output, proceeding` instead of returning void. This applies even when a later tool call is planned.
- Terminal output parses differently per session; never assume panes are alive without caller-visible output
- Time-gated tool calls: prefer finite checks; strip blind sleep loops
- gbrain tooling is optional; if missing, note clearly and proceed
- Indexer path evolves; prioritize running known-good entry point over assumed module layout
- Absent evidence is not fatal: empty `find`/`ls` outputs mean no data samples, so append "no samples found" to report and continue instead of blocking the cycle.
- Empty-response guard: cron run must emit at least one non-blank status line before exit. If a response would be blank after tool actions in monitor/mcp-builder mode, write fallback status line instead of void.

## Evidence Tracking
Always include: curator runs, COORD token counts/models, pane titles, delegation steers sent, skill paths created, last observed timestamps for alpha-logs and vault delta files.

## Gbrain Probe Rules (New)
Probe gbrain CLI with this exact order, short timeout:
1. `gbrain doctor 2>&1 | head -50` (timeout 20s)
2. `timeout 10 gbrain list --limit 1` (timeout 15s)
Never call `gbrain list` without `timeout`. If it hangs, kill and continue.
If `gbrain serve` PIDs exist but `gbrain doctor` still reports DB connection failures in cron contexts, treat as known PGLite state and skip MCP timeline. Do not loop probing.
When sync shows 51+ unacknowledged failures: `gbrain sync --skip-failed --no-embed --dry-run` to clear surface level; if it prints "Already up to date", accept it and move on.
- gbrain CLI often entirely missing on fresh hosts — probe once via PATH; if absent, skip timeline-add and note in report; do not loop.
- Indexer relative imports commonly break after refactors; if `python3 -m src.cli ...` fails, capture error and report, optionally write fallback index note files.
- tmux sessions may not exist in headless cron contexts; never escalate to interactive follow-up prompts.
- live-sync `tail -c` can abort on rotated logs; capture snippet and continue.
- live-sync abort (e.g. `tail -c ... Aborted (core dumped)`) is non-fatal; if retry does not advance, capture available live-sync output and fall back to monitoring existing reproduction data under `/home/ae/obsidian-alpha-vault` or `alpha-logs` instead of halting the cycle.
- live-sync hang: `live-sync.sh once` can hang indefinitely in cron/monitor contexts (observed 120s+). Wrap invocation in `timeout 120` and treat timeout as non-fatal evidence. Fall back to directory listing of `/home/ae/alpha-logs` and `/home/ae/obsidian-alpha-vault`.
- gbrain serve HTTP health 200 does NOT mean gbrain CLI works: the bun serve process may answer `/health` while every CLI command crashes with PGLite WASM. Always probe CLI directly (`gbrain doctor`, `gbrain list --limit 1`) before trusting sync.
- Verify MCP scaffold syntax after any change with `python -m py_compile <file.py>`.
- MCP builder override in monitor mode must short-circuit normal gbrain probing to avoid silent hangs.
- Do not blank-exit when mcp-builder override activated; ensure report emits before session ends.
- Report emission rule: after any tool action in monitor mode, NEVER finish with blank/empty response. Emit at least one non-blank status line. If tool results are empty/absent, write a fallback status line (e.g., "tool X returned no output, proceeding") instead of returning void.
- Vault may be empty or contain only metadata files on initial runs; do not treat as failure. Continue and report only.
- In cron contexts, tmux may be absent entirely; tmux failures are normal, not abnormal, and must not block downstream steps.

## PGLite WASM Crash Detection (2026-08-01)
gbrain v0.18.2+ may fail ALL CLI operations (serve, list, sync, config, doctor) with:
```
PGLite failed to initialize its WASM runtime.
  This is most commonly the macOS 26.3 WASM bug: https://github.com/garrytan/gbrain/issues/223
  Run `gbrain doctor` for a full diagnosis.
  Original error: Aborted(). Build with -sASSERTIONS for more info.
```
Observed on Linux 6.x kernels too (6.17.0-40-generic confirmed 2026-08-01). When this hits: no gbrain operations possible. Do NOT retry. Report "gbrain PGLite WASM = systemic blocker" and move on. Fix requires upstream gbrain update or downgrade to pre-PGLite version.
- gbrain serve exit code 99 in cron/automated contexts (no stdio consumer attached): prints "Starting GBrain MCP server (stdio)..." then exits 99 within seconds. This is NOT a crash — expected when no client consuming stdio. In cron loops, don't treat exit 99 as failure. Check `gbrain doctor` instead for actual DB health.
- gbrain list/search timeout under embed pressure: when `gbrain embed --stale` running with high RSS (10GB+), list and search may hang/timeout. Use short timeout (5-10s) for list calls during embed phase, or skip list entirely and report "DB under embed pressure."
- gbrain CLI commands: `gbrain timeline-list` does NOT exist (returns "Unknown command"). For health overview use `gbrain doctor`. For listing pages use `gbrain list --limit N`. Don't guess subcommands — run `gbrain --help` first.

## Indexer DB Path Correction (2026-08-01)
Indexer DB path for vault-indexer: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db` (NOT `.indexer-out/index.db`). Check freshness via `ls -la <path>` rather than relying on indexer CLI.

## MCP Scaffold Verification (2026-08-01)
MCP servers staged under `/home/ae/AE/03_Vault/odysseus/mcp_servers/`:
- `hermes_server.py` — 6 tools (health, service_status, recent_logs, list_pages, read_page, indexer_status)
- `vault_indexer_server.py` — 5 tools (health, list, get, search, logs)
- `mcp_manager.py` — probes both servers via stdio MCP client
Verify with: `python mcp_manager.py` from odysseus dir. Expected: both servers report "ready" with tool lists.

## Sync Status
`hermes sync now` returns "sync unavailable: not enabled for your account yet." Requires org setup. Note in report; do not block cycle.

## Indexer Entrypoint Caveat (New)
This repo's `obsidian-indexer` has no confirmed runnable module entrypoint at `python3 -m src.cli ...` or `python3 -m src.indexer ...`; direct execution of `src/cli.py` fails on relative imports.
This skill now treats indexer as optional in G2 cycle. Process: probe for a runnable CLI once, capture exact error, write fallback note `$OUT/indexer_fallback_<date -I>.md`, continue.

## Scripts
- `scripts/group2_cycle.sh`: execute full monitor cycle once (assumes live-sync path as specified).

## References
- references/report-format.md: exact RINGMASTER REPORT block structure.
- references/evidence-pack.md: exemplar evidence snippets and timestamp rationale.
- references/meta-delegation-pattern.md: meta-delegator via mcp-builder for pane self-delegation.
- references/droid-mission-execution.md: /missions subtask integration.
- references/live-sync-fallback-snippet.md: concrete live-sync state line patterns when tail abort occurs but stdout still emits usable evidence.
- references/gbrain-pglite-wasm-bug.md: PGLite WASM crash signature, detection, workaround, and related gbrain/cron behaviors.

## Integration
This skill is the integration hub for: caveman, mcp-builder, alpha-logs live-sync, obsidian-indexer, odysseus MCP scaffold path, live pane state capture, and GROUP2 report format.