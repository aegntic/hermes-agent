# G2 Loop Evidence — 2026-08-01 (Session)

**Date**: 2026-08-01T04:00:00+10:00 (cron run)
**Job**: group2_loop (7f73861eb19e) — hourly, skills=[caveman, mcp-builder], workdir=/home/ae/AE
**Model**: nemotron-3-ultra-free / opencode-zen
**Status**: RUNNING (dbbdcc456fee4573b55e9fffabb3c5f8) since 04:00:36; prev run FAILED 03:00:34 HTTP 502

---

## Evidence Collected

### Cron / Env
- `hermes cron list`: 7 active jobs including group2_loop, StealthTrace 4H, Systemic Brief pipeline (5), Health Monitor hourly
- `hermes cron runs 7f73861eb19e`: current RUNNING, prev FAILED (HTTP 502), 4 completes prior
- `ps aux | grep group2`: no separate process (runs in Hermes cron context)

### gbrain — SYSTEMIC BLOCKER CONFIRMED
```
gbrain doctor:
  [WARN] resolver_health: Could not find skills directory
  [WARN] sync_failures: 94 unacknowledged sync failure(s)
  [WARN] connection: Could not connect to configured DB
  Health score: 85/100

gbrain sync --once:
  PGLite failed to initialize its WASM runtime.
  This is most commonly the macOS 26.3 WASM bug: https://github.com/garrytan/gbrain/issues/223
  Original error: Aborted(). Build with -sASSERTIONS for more info.
```
- **Confirmed on Linux 6.17.0-40-generic** (not just macOS 26.3)
- `gbrain --version` works; ALL PGLite-initializing commands crash
- Local status cache: `status: "broken-config"` (cached 2025-06-30)
- Sync state stale: last_sync 2025-05-31 (rektdexter source page_count=0)
- gbrain-obsidian-sync watcher (PID 2925) still cycles cleanly — independent of CLI breakage

### Indexer — HEALTHY
- Entry point: `python -m src.cli` (NOT `src.indexer` — `main` not exported)
- Stats: 200 projects, 87806 files, 449369 experiences, 477 AgentDB patterns
- DBs:
  - `/home/ae/AE/03_Vault/obsidian-indexer/.indexer-out/index.db` (2.0MB, Jul 2)
  - `/home/ae/AE/03_Vault/obsidian-indexer/.indexer-out/reasoningbank.db` (1.4MB)
- ReasoningBank: patterns=0, experiences=449369, strategies=1, agentdb_patterns=477

### Rektdexter / Soldexter
- rektdexter: EXISTS at `/home/ae/AE/01_Laboratory/rektdexter/` — full monorepo (agent/engine/frontend)
- soldexter: **ABSENT** — no directory at `/home/ae/AE/01_Laboratory/soldexter/`
- rektdexter CLAUDE.md references "Soldexter CLI (Bun/TS)" as agent subsystem

### MCP Servers (Odysseus) — VERIFIED
| Server | Path | Tools | Status |
|--------|------|-------|--------|
| hermes_server.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py` | 7 | Syntax OK, detects PGLite broken |
| vault_tools.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_tools.py` | 5 | FastMCP, SQLite-backed |
| mcp_manager_probe.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/mcp_manager_probe.py` | — | Probes hermes_server via stdio |
| (others) | email, image_gen, memory, rag | — | Present |

- `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py` — **DOES NOT EXIST** (skill notes this)
- `mcp_manager_probe.py` is the actual manager/client in mcp_servers/

### Alpha-Logs
- gbrain-status.txt: "2026-06-06T18:06:11 manual timeline fallback", "2026-06-06T13:01:38 gbrain_degraded"
- gbrain-obsidian-sync.log: clean cycles 03:52, 03:57, 04:02, 04:07 — "0 imported, 4 skipped, embed=0"
- No errors since 2026-06-08

---

## Corrections to Skill Knowledge

1. **Indexer entry point**: `python -m src.cli` (confirmed) — cron-gbrain-monitor has this right; hermes-group-monitoring says `src.indexer` is no-op shim (partially correct — `src.cli` is the real entry)

2. **Indexer DB path**: `/home/ae/AE/03_Vault/obsidian-indexer/.indexer-out/index.db` (not `~/.local/obsidian_index.db`)

3. **gbrain PGLite WASM**: Confirmed on Linux 6.17.0-40-generic kernel — not just macOS

4. **mcp_manager.py**: Does not exist at `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py`; actual probe is at `mcp_servers/mcp_manager_probe.py`

5. **Soldexter**: Absent — only rektdexter exists; soldexter is a subsystem within rektdexter (agent/)

6. **cron group2_loop 502**: HTTP 502 at 03:00:34 may be transient gateway issue; current run started 04:00:36

---

## Commands That Worked

```bash
# Cron status
hermes cron list
hermes cron runs 7f73861eb19e

# gbrain
gbrain doctor
gbrain sync --once  # fails with PGLite WASM

# Indexer
cd /home/ae/AE/03_Vault/obsidian-indexer
python -m src.cli stats --json
python -m src.cli --help

# Service discovery
ps aux | grep -E "(gbrain|obsidian|rekt|sol)"
ss -tlnp

# MCP server syntax check
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_servers/vault_tools.py
```

---

## Report Emitted

RINGMASTER REPORT HERMES-G2 delta block with the evidence now: [full report delivered]