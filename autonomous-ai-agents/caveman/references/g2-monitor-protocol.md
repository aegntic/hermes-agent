# G2 Monitor Protocol

## Fixed Report Shape
- Prefix line required:
  `RINGMASTER REPORT HERMES-G2 delta block with the evidence now:`
- Telemetry lines (exact keys, keep terse):
  - `[curl]` status + evidence
  - `[tasking]` env-derived intent
  - `[model]` id or `n/a`
  - `[token]` source + recency
- Then meta delta block:
  - layer, layer-active, REKT/SOL status, on-track, fallback notes
  - numbered deltas with discoveries + next step per line

## Pivot to MCP Builder in Monitor Mindset
- If `mcp-builder` activates mid-monitor:
  - keep caveman full, rate-limit short
  - disable gbrain probing loop (avoid no-remote/runaway)
  - scaffold under `/home/ae/AE/03_Vault/odysseus/`
    - existing server stub: `mcp_servers/hermes_server.py`
    - manager helpers: `src/mcp_manager.py`
  - persist delegated subtask list back to monitoring state for resume

## Conservative Resource Rules
- limit tmux captures to small pane snapshots
- avoid recursive log curls
- do not probe gbrain when MCP unreachable; note degraded state and proceed

## Known Degraded States (2026-06-08)
- gbrain serve zombie: 3 PIDs (1226100, 1781482, 1791205) with 0 sockets. `gbrain list` times out. Kill all + restart single instance.
- gbrain embed --stale consuming 14GB+ RSS → DB pressure causes list/search timeouts. Skip list during embed, resume after.
- Sync accumulating YAML-parse failures (51+ unacknowledged). `gbrain sync --skip-failed` to clear, then fix source files.
- hermes-curator binary not found on PATH. Curator task skipped gracefully.
- No tmux sessions exist in cron context — pane-based monitoring (3/4/5) not applicable. Skip pane checks, report N/A.

## MCP Server Inventory (odysseus)
- `hermes_server.py` (256 LOC) — 6 tools: health, service_status, recent_logs, list_pages, read_page, indexer_status
- `email_server.py` (1609 LOC) — 10+ tools (Resend)
- `memory_server.py` (207 LOC) — 1 tool
- `rag_server.py` (160 LOC) — 1 tool
- `image_gen_server.py` (166 LOC) — 1 tool
- `_common.py` (22 LOC) — shared utils
- Total: 2420 LOC across 6 servers at `/home/ae/AE/03_Vault/odysseus/mcp_servers/`
