# G2 Curator Monitor Cycle — 2026-08-01

Reference run of the `group2_loop` cron curator task (caveman + mcp-builder skills active).

## What the loop does

1. Sync: `gbrain sync --once --skip-failed`
2. Indexer: `cd 03_Vault/obsidian-indexer && python -m src.indexer --once`
3. Monitor 3-4-5 panes: check tmux session, `/home/ae/AE/logs/master/ringmaster-reports.log`, worker dirs
4. gbrain health: `gbrain doctor`, `gbrain list`, `ss -tlnp` for gbrain serve sockets
5. MCP-builder activation: verify/patch `03_Vault/odysseus/mcp_servers/hermes_server.py` and `vault_indexer_server.py`, register in `.mcp.json`
6. Emit `RINGMASTER REPORT HERMES-G2 delta block with the evidence now:`

## Verified command snippets

Indexer run (vault path):
```bash
cd /home/ae/AE/03_Vault/obsidian-indexer
python -m src.indexer --once
```

MCP server syntax check:
```bash
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_servers/vault_indexer_server.py
```

MCP probe via mcp_manager_probe.py:
```bash
cd /home/ae/AE/03_Vault/odysseus
python mcp_manager_probe.py
```

MCP registration in `.mcp.json`:
```json
"odysseus-hermes": {
  "command": "/home/ae/.hermes/hermes-agent/venv/bin/python",
  "args": ["/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py"],
  "env": { "GBRAIN_BIN": "/home/ae/.bun/bin/gbrain" }
}
```

Gateway health check:
```bash
curl -s http://localhost:8644/health
```

## Known blockers on this system

- gbrain v0.18.2 PGLite WASM runtime crash — all CLI ops fail with "PGLite failed to initialize its WASM runtime" (upstream issue garrytan/gbrain#223, affects Linux 6.x kernels too). When hit: report "gbrain PGLite WASM = systemic blocker" and skip all gbrain CLI steps.
- `gbrain serve` exits 99 in cron/automated context with no stdio consumer — expected, not a crash. Check `gbrain doctor` for actual DB health.
- `gbrain sync --skip-failed` reports "Already up to date" while `gbrain doctor` still shows sync failures; always run `doctor` to cross-check.
- `gbrain list` output has nested `gbrain/` prefix corruption (stable, not worsening).
- 94 unacknowledged YAML parse failures in Daily/2026-03-02.md, Daily/2026-03-03.md, Decisions/decision-semantic-memory-local-embedding.md, etc.
- `gbrain timeline-add` only accepts `YYYY-MM-DD` dates; ISO timestamps rejected.
- Indexer DB schema: `files` table (not `documents`), `projects` table; ReasoningBank: `experiences`, `patterns`, `strategies`, `meta_observations` tables.
- Gateway runs on port 8644 (not 8080).

## 2026-08-01 run evidence

- `gbrain sync --skip-failed` → PGLite WASM crash, all CLI ops blocked
- `gbrain doctor` → health 85/100, 94 sync failures, DB unreachable (filesystem checks only)
- `gbrain-obsidian-sync` watcher → PID 2925 active, 5-min cycles, last cycle 01:07: 0 imported, 4 skipped
- Indexer: `python -m src.indexer --once` → exit 0, no output (DBs fresh)
- Indexer DBs: index.db 2.0MB (3748 files, 6 projects), reasoningbank.db 1.4MB (3748 experiences, 0 patterns, 1 strategy)
- tmux session absent, no active panes 3-4-5
- MCP: `hermes_server.py` 6 tools OK, `vault_indexer_server.py` 5 tools OK (vault_indexer_health, vault_indexer_list, vault_indexer_get, vault_indexer_search, vault_indexer_logs)
- Gateway: PID 2862855 on :8644, health OK
- rektdexter/soldexter: no processes detected
- cron: 7 jobs active, group2_loop last run 00:42 OK

## Report template

```
RINGMASTER REPORT HERMES-G2 delta block with the evidence now:
[curl] OK/NO — <service> <port> <health>
[tasking] group2 cron curator loop — sync/indexer/monitor/mcp-builder
[model] <model id>
[token] <count/summary>
DELTA:
- sync: ...
- indexer: ...
- gbrain: ...
- monitor 3-4-5: ...
- mcp-builder: ...
Next: ...
```