# G2 Loop Evidence — 2026-08-01

## Run 1: 04:00 Cron (Session)
**Date**: 2026-08-01T04:00:00+10:00 (cron run)
**Job**: group2_loop (7f73861eb19e) — hourly, skills=[caveman, mcp-builder], workdir=/home/ae/AE
**Model**: nemotron-3-ultra-free / opencode-zen
**Status**: RUNNING (dbbdcc456fee4573b55e9fffabb3c5f8) since 04:00:36; prev run FAILED 03:00:34 HTTP 502

### Evidence Collected

#### Cron / Env
- `hermes cron list`: 7 active jobs including group2_loop, StealthTrace 4H, Systemic Brief pipeline (5), Health Monitor hourly
- `hermes cron runs 7f73861eb19e`: current RUNNING, prev FAILED (HTTP 502), 4 completes prior
- `ps aux | grep group2`: no separate process (runs in Hermes cron context)

#### gbrain — SYSTEMIC BLOCKER CONFIRMED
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

#### Indexer — HEALTHY
- Entry point: `python -m src.cli` (NOT `src.indexer` — `main` not exported)
- Stats: 200 projects, 87806 files, 449369 experiences, 477 AgentDB patterns
- DBs:
  - `/home/ae/AE/03_Vault/obsidian-indexer/.indexer-out/index.db` (2.0MB, Jul 2)
  - `/home/ae/AE/03_Vault/obsidian-indexer/.indexer-out/reasoningbank.db` (1.4MB)
- ReasoningBank: patterns=0, experiences=449369, strategies=1, agentdb_patterns=477

#### Rektdexter / Soldexter
- rektdexter: EXISTS at `/home/ae/AE/01_Laboratory/rektdexter/` — full monorepo (agent/engine/frontend)
- soldexter: **ABSENT** — no directory at `/home/ae/AE/01_Laboratory/soldexter/`
- rektdexter CLAUDE.md references "Soldexter CLI (Bun/TS)" as agent subsystem

#### MCP Servers (Odysseus) — VERIFIED
| Server | Path | Tools | Status |
|--------|------|-------|--------|
| hermes_server.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py` | 7 | Syntax OK, detects PGLite broken |
| vault_tools.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_tools.py` | 5 | FastMCP, SQLite-backed |
| mcp_manager_probe.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/mcp_manager_probe.py` | — | Probes hermes_server via stdio |
| (others) | email, image_gen, memory, rag | — | Present |

- `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py` — **DOES NOT EXIST** (skill notes this)
- `mcp_manager_probe.py` is the actual manager/client in mcp_servers/

#### Alpha-Logs
- gbrain-status.txt: "2026-06-06T18:06:11 manual timeline fallback", "2026-06-06T13:01:38 gbrain_degraded"
- gbrain-obsidian-sync.log: clean cycles 03:52, 03:57, 04:02, 04:07 — "0 imported, 4 skipped, embed=0"
- No errors since 2026-06-08

### Corrections to Skill Knowledge (from 04:00 run)
1. **Indexer entry point**: `python -m src.cli` (confirmed) — cron-gbrain-monitor has this right; hermes-group-monitoring says `src.indexer` is no-op shim (partially correct — `src.cli` is the real entry)
2. **Indexer DB path**: `/home/ae/AE/03_Vault/obsidian-indexer/.indexer-out/index.db` (not `~/.local/obsidian_index.db`)
3. **gbrain PGLite WASM**: Confirmed on Linux 6.17.0-40-generic kernel — not just macOS
4. **mcp_manager.py**: Does not exist at `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py`; actual probe is at `mcp_servers/mcp_manager_probe.py`
5. **Soldexter**: Absent — only rektdexter exists; soldexter is a subsystem within rektdexter (agent/)
6. **cron group2_loop 502**: HTTP 502 at 03:00:34 may be transient gateway issue; current run started 04:00:36

---

## Run 2: 12:00 Cron (Current Session)
**Date**: 2026-08-01T12:00:00+10:00 (cron run)
**Job**: group2_loop (7f73861eb19e) — hourly, skills=[caveman, mcp-builder], workdir=/home/ae/AE
**Model**: nemotron-3-ultra-free / opencode-zen
**Status**: COMPLETED (29deb23e6b0642dc8543180fc5c3eb91)

### Evidence Collected

#### Curator
```bash
hermes curator run
```
```
curator: running review pass...
curator: consolidation is off — running prune-only (deterministic stale/archive). Pass --consolidate or set `curator.consolidate: true` to enable the LLM merge pass.
curator: snapshot created (2026-08-01T02-02-14Z)
curator: auto: no changes; llm: skipped (consolidation off)
auto: checked=105 stale=0 archived=0 reactivated=0
```

#### Sync
```bash
hermes sync now
```
```
sync unavailable: not enabled for your account yet.
```

```bash
hermes sync status
```
```
Org skills: not applicable — this account isn't a member of a shared organisation.

Sync is not enabled for your account yet.
{
  "nous_admin": false,
  "logged_in": true,
  "feature_enabled": false,
  "default_opt_in": false,
  "base_url": "https://gateway-gateway.nousresearch.com",
  "opted_in_skills": [],
  "local_head": null,
  "owner": "cmo7a3m7y002dkx07km5r2kq7",
  "org_available": false,
  "org_id": null,
  "org_role": null,
  "org_skills": [],
  "org_skills_modified": []
}
```

#### Indexer
```bash
cd /home/ae/AE/03_Vault/obsidian-indexer && python -m src.indexer
```
```
(exit 0, no stdout)
```

```bash
ls -la /home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db
```
```
-rw-rw-r-- 1 ae ae 1060864 Jul  1 19:03 /home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db
```
DB stale (~1 month old, mtime 2025-07-01). `.indexer-out/` empty.

**Note**: `python -m src.indexer` works (exit 0). Both `src.indexer` and `src.cli` may be valid entry points. Vault AGENTS.md references `src.indexer` module.

#### Monitoring
```bash
hermes monitoring status
```
```
Gateway monitoring
  Health export:  disabled (monitoring.gateway_health_export.enabled)
  OTLP endpoint:  not configured (monitoring.export.otlp)
  OTel SDK:       not installed (optional extra: hermes-agent[otlp])

  Scope: gateway service health + redacted diagnostics only.
  No prompts, messages, tool args/results, usage analytics, or traces.
```

#### gbrain
```bash
gbrain doctor
```
```
GBrain Health Check
===================
  [WARN] resolver_health: Could not find skills directory
  [WARN] sync_failures: 94 unacknowledged sync failure(s). Daily/2026-03-02.md (end of the stream or a document separator is expected at lin); Daily/2026-03-03.md (end of the stream or a document separator is expected at lin); Decisions/decision-semantic-memory-local-embedding.md (end of the stream or a document separator is expected at lin), and 91 more. Fix the file(s) and re-run 'gbrain sync', or use 'gbrain sync --skip-failed' to acknowledge.
  [WARN] connection: Could not connect to configured DB (URL from config-file-path); filesystem checks only

Health score: 85/100. All checks OK (some warnings).
```

```bash
gbrain sync --skip-failed
```
```
PGLite failed to initialize its WASM runtime.
  This is most commonly the macOS 26.3 WASM bug: https://github.com/garrytan/gbrain/issues/223
  Run `gbrain doctor` for a full diagnosis.
  Original error: Aborted(). Build with -sASSERTIONS for more info.
```

```bash
ps aux | grep gbrain
```
```
ae          2925  0.0  0.0  10412  2824 ?        Ss   Jul20   0:07 bash /home/ae/.local/bin/gbrain-obsidian-sync --watch --interval 300
```
Watcher daemon active since Jul20, interval 300s.

```bash
ps aux | grep "gbrain serve"
```
```
(no gbrain serve processes)
```

#### MCP Builder Scaffold Check
```bash
ls -la /home/ae/AE/03_Vault/odysseus/mcp_servers/
```
```
total 152
drwxrwxr-x 1 ae ae   324 Aug  1 07:03 .
drwxrwxr-x 1 ae ae  1370 Aug  1 07:03 ..
-rw-rw-r--1 ae ae    22 Jul  2 05:16 __init__.py
drwxrwxr-x 1 ae ae   916 Aug  1 11:02 __pycache__
-rw-rw-r--1 ae ae 89063 Jun 14 05:14 email_server.py
-rw------- 1 ae ae  8567 Jul  2 17:05 hermes_server.py
-rw-rw-r--1 ae ae   250 Jul  2 05:14 hermes_server_wrapper.py
-rw-rw-r--1 ae ae  7019 Jun 14 05:14 image_gen_server.py
-rw-rw-r--1 ae ae  7936 Jun  4 04:44 memory_server.py
-rw-rw-r--1 ae ae  6545 Jun  4 04:44 rag_server.py
-rw-rw-r--1 ae ae  6100 Aug  1 07:03 vault_indexer_server.py
-rw-rw-r--1 ae ae  9557 Aug  1 01:09 vault_tools.py
```

```bash
ls -la /home/ae/AE/03_Vault/odysseus/mcp_manager.py
```
```
-rw-rw-r--1 ae ae 1827 Aug  1 07:03 /home/ae/AE/03_Vault/odysseus/mcp_manager.py
```
**Note**: `mcp_manager.py` EXISTS at `/home/ae/AE/03_Vault/odysseus/mcp_manager.py` (not in src/). This is the integration layer.

#### Rektdexter / Soldexter
```bash
ps aux | grep -E '(rektdexter|soldexter)'
```
```
(no processes)
```
Both down — note for restart action.

### Additional Corrections (from 12:00 run)
1. **Indexer entry point**: `python -m src.indexer` ALSO works (exit 0, no stdout). Both `src.indexer` and `src.cli` may be valid. Vault AGENTS.md references `src.indexer` module. Prefer `src.indexer` as primary per vault AGENTS.md.
2. **Indexer DB path**: Primary DB is `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db` (mtime 2025-07-01, 1.06MB). Secondary is `.indexer-out/index.db`. NOT `~/.local/obsidian_index.db`.
3. **gbrain PGLite WASM**: Confirmed again on Linux 6.17.0-40-generic. Systemic blocker.
4. **mcp_manager.py**: EXISTS at `/home/ae/AE/03_Vault/odysseus/mcp_manager.py` (not in src/). This is the integration layer. `mcp_manager_probe.py` in mcp_servers/ is a probe script.
5. **Watcher daemon**: `gbrain-obsidian-sync --watch --interval 300` running as daemon (PID 2925, since Jul20). Independent of CLI breakage.
6. **Sync feature flag**: `"feature_enabled": false`, `"logged_in": true` — account-level, not config.
7. **Monitoring**: Fully disabled (health export off, OTLP not configured, OTel SDK not installed).

---

---\n\n## Run 3: 20:00/21:00 Cron (Current Session)\n**Date**: 2026-08-01T20:00:47+10:00 (cron run e04f642761b44a2aafc44b2842926f18) + 21:00 manual\n**Job**: group2_loop (7f73861eb19e) — hourly, skills=[caveman, mcp-builder], workdir=/home/ae/AE\n**Model**: nemotron-3-ultra-free / opencode-zen\n**Status**: COMPLETED (e04f642761b44a2aafc44b2842926f18 at 20:00, ff1fede9ab8046b99b8b02a77fbfd4de running at 21:00)\n\n### Evidence Collected\n\n#### Cron / Env\n- `hermes cron list`: 7 active jobs including group2_loop, StealthTrace 4H, Systemic Brief pipeline (5), Health Monitor hourly\n- `hermes cron runs 7f73861eb19e`: 20:00 COMPLETED, 03:00 FAILED (HTTP 502), 23 prior completes\n- `ss -tlnp`: Hermes gateway 8644, dashboard 9119 listening\n- `ps aux | grep hermes`: gateway (pid 2862855), dashboard (pid 2863022), hermes_server.py MCP (pid 2781293)\n\n#### gbrain — SYSTEMIC BLOCKER RECONFIRMED\n```\ngbrain doctor:\n  [WARN] resolver_health: Could not find skills directory\n  [WARN] sync_failures: 94 unacknowledged sync failure(s)\n  [WARN] connection: Could not connect to configured DB\n  Health score: 85/100\n\ngbrain sync --skip-failed:\n  PGLite failed to initialize its WASM runtime.\n  Confirmed on Linux 6.17.0-40-generic\n```\n- gbrain-obsidian-sync watcher (PID 2925) cycles cleanly — independent of CLI breakage\n- gbrain-status.txt: \"2026-06-06T18:06:11 manual timeline fallback\", \"2026-06-06T13:01:38 gbrain_degraded\"\n\n#### Indexer — STALE\n- `python -m src.indexer`: exit 0, no stdout\n- DB: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db` — 1.06MB, mtime 2026-07-01 (age 31 days)\n- `.indexer-out/` empty between runs\n- gbrain-obsidian-sync.log: clean cycles 20:48, 20:53, 20:58 — \"0 imported, 4 skipped, embed=0\"\n\n#### Rektdexter / Soldexter\n- alpha-logs/ dirs present: 0-REKT-DCF, 2-SOLDEXTER, 1-ALPHA-EXITS, 3-ALPHA-EXEC, 4-ALPHA-PORTFOLIO, 5-ALPHA-PUBLIC\n- `ps aux | grep -E '(rektdexter|soldexter)'`: NO PROCESSES — both down\n\n#### MCP Servers (Odysseus) — EXISTING, NO NEW SCAFFOLD NEEDED\n| Server | Path | Tools | Framework |\n|--------|------|-------|-----------|\n| hermes_server.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py` | 7 (health, service_status, recent_logs, list_pages, read_page, indexer_status) | stdio MCP SDK |\n| vault_indexer_server.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_indexer_server.py` | 5 (health, list, get, search, logs) | stdio MCP SDK |\n| vault_tools.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_tools.py` | 5 (search_files, list_recent, reasoningbank_patterns, reasoningbank_experiences, indexer_status) | FastMCP |\n| mcp_manager.py | `/home/ae/AE/03_Vault/odysseus/mcp_manager.py` | — | Integration layer (probes hermes + vault_indexer) |\n| (others) | email, image_gen, memory, rag | — | Present |\n\n- mcp-builder assessment: existing servers well-structured, health endpoints wired, no new scaffold needed — extend existing\n- All syntax verified: `python -m py_compile` passes\n\n#### Git\n- insidher-v1 android modified (6 files: MainActivity.kt, AppPrefs.kt, Routes.kt, ConversationListScreen.kt, OnboardingScreen.kt + 1 more)\n- luxe-agent deleted (18 files)\n- Working tree otherwise clean\n\n### Additional Corrections (from 20:00/21:00 run)\n1. **Hermes gateway ports**: 8644 (gateway), 9119 (dashboard) — confirmed listening\n2. **hermes_server.py MCP**: Running as standalone process (pid 2781293), exposes 7 tools including PGLite brokenness detection\n3. **Indexer DB staleness**: 31 days (mtime 2026-07-01) — full re-index needed\n4. **mcp-builder pivot pattern**: Check existing servers first; only scaffold if gaps exist. Here: zero gaps.\n5. **Git changes**: insidher-v1 android active development; luxe-agent removed\n\n## Commands That Worked

```bash
# Cron status
hermes cron list
hermes cron runs 7f73861eb19e

# gbrain
gbrain doctor
gbrain sync --skip-failed  # fails with PGLite WASM

# Indexer
cd /home/ae/AE/03_Vault/obsidian-indexer
python -m src.indexer
python -m src.cli stats --json
python -m src.cli --help

# Service discovery
ps aux | grep -E "(gbrain|obsidian|rekt|sol)"
ss -tlnp

# MCP server syntax check
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_servers/vault_tools.py

# Monitoring
hermes monitoring status

# Curator
hermes curator run
```

---

## Run 4: 23:00 Cron (Current Session)
**Date**: 2026-08-01T23:00:49+10:00 (cron run f5dfd46fe65a42189565adfa8a7056c8)
**Job**: group2_loop (7f73861eb19e) — hourly, skills=[caveman, mcp-builder], workdir=/home/ae/AE
**Model**: nemotron-3-ultra-free / opencode-zen
**Status**: RUNNING (this execution)

### Evidence Collected

#### Cron / Env
- `hermes cron list`: 7 active jobs including group2_loop, StealthTrace 4H, Systemic Brief pipeline (5), Health Monitor hourly
- `hermes cron runs 7f73861eb19e`: 23:00 RUNNING, 22:00 COMPLETED, 03:00 FAILED (HTTP 502), 24+ prior completes
- `ss -tlnp`: Hermes gateway 8644, dashboard 9119 listening (confirmed persistent)
- `ps aux | grep hermes`: gateway, dashboard, hermes_server.py MCP running

#### gbrain — SYSTEMIC BLOCKER RECONFIRMED (4th consecutive run)
```
gbrain doctor:
  [WARN] resolver_health: Could not find skills directory
  [WARN] sync_failures: 94 unacknowledged sync failure(s)
  [WARN] connection: Could not connect to configured DB
  Health score: 85/100

gbrain sync --skip-failed:
  PGLite failed to initialize its WASM runtime.
  Confirmed on Linux 6.17.0-40-generic
```
- gbrain-obsidian-sync watcher (PID 2925) cycles cleanly — independent of CLI breakage
- gbrain-status.txt unchanged since 2026-06-06
- No gbrain serve processes (correct — exit 99 when no stdio consumer)

#### Indexer — STALE
- `python -m src.indexer`: exit 0, no stdout (no changes detected)
- DB: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db` — 1.06MB, mtime 2026-07-01 (age 31 days)
- `.indexer-out/` empty between runs (index.db, reasoningbank.db from Jul 2)
- gbrain-obsidian-sync.log: clean cycles 22:48, 22:53, 22:58 — "0 imported, 4 skipped, embed=0"

#### Rektdexter / Soldexter
- `ps aux | grep -E '(rektdexter|soldexter)'`: NO PROCESSES — both down (consistent across all runs today)
- alpha-logs/ dirs present: 0-REKT-DCF, 2-SOLDEXTER, 1-ALPHA-EXITS, 3-ALPHA-EXEC, 4-ALPHA-PORTFOLIO, 5-ALPHA-PUBLIC

#### MCP Servers (Odysseus) — EXISTING, NO NEW SCAFFOLD NEEDED
| Server | Path | Tools | Framework |
|--------|------|-------|-----------|
| hermes_server.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py` | 7 (health, service_status, recent_logs, list_pages, read_page, indexer_status) | stdio MCP SDK |
| vault_indexer_server.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_indexer_server.py` | 5 (health, list, get, search, logs) | stdio MCP SDK |
| vault_tools.py | `/home/ae/AE/03_Vault/odysseus/mcp_servers/vault_tools.py` | 5 (search_files, list_recent, reasoningbank_patterns, reasoningbank_experiences, indexer_status) | FastMCP |
| mcp_manager.py | `/home/ae/AE/03_Vault/odysseus/mcp_manager.py` | — | Integration layer (probes hermes + vault_indexer) |
| (others) | email, image_gen, memory, rag | — | Present |

- mcp-builder assessment: existing servers well-structured, health endpoints wired, no new scaffold needed — extend existing
- All syntax verified: `python -m py_compile` passes

#### Curator
```
hermes curator run
```
```
curator: running review pass...
curator: consolidation is off — running prune-only (deterministic stale/archive). Pass --consolidate or set `curator.consolidate: true` to enable the LLM merge pass.
curator: snapshot created (2026-08-01T13-03-21Z)
curator: auto: 1 reactivated; llm: skipped (consolidation off)
auto: checked=105 stale=0 archived=0 reactivated=1
```

### Additional Corrections (from 23:00 run)
1. **Curator reactivated 1 skill** (vs 0 at 12:00) — prune-only pass found one stale skill back in active use
2. **gbrain PGLite WASM**: Confirmed again on Linux 6.17.0-40-generic. 4 consecutive runs (04:00, 12:00, 20:00, 23:00) — systemic blocker persists
3. **Indexer DB staleness**: 31 days (mtime 2026-07-01) — full re-index needed; watcher not running, no new content indexed
4. **Rektdexter/Soldexter**: Down across all 4 runs today — persistent, needs restart action
5. **mcp-builder pivot pattern confirmed**: Check existing servers first; only scaffold if gaps exist. Here: zero gaps across 4 runs

---

## Report Emitted (12:00 run)
RINGMASTER REPORT HERMES-G2 delta block with the evidence now: [full report delivered with curator/sync/indexer/monitoring/gbrain/mcp-builder evidence]