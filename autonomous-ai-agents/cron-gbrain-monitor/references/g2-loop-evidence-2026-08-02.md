# G2 Loop Evidence — 2026-08-02

## Run: 05:00 Cron (Session)
**Date**: 2026-08-02T05:02:42+10:00 (cron run 8045a20a5edf40d8ba6e6534583d4413)
**Job**: group2_loop (7f73861eb19e) — hourly, skills=[caveman, mcp-builder], workdir=/home/ae/AE
**Model**: nemotron-3-ultra-free / opencode-zen
**Status**: COMPLETED (this execution)

### Evidence Collected

#### Cron / Env
- `hermes cron list`: 7 active jobs including group2_loop, StealthTrace 4H, Systemic Brief pipeline (5), Health Monitor hourly
- `hermes cron run 7f73861eb19e --accept-hooks`: Triggers job manually, returns "Triggered job: group2_loop ... Ran now: succeeded."
- `ss -tlnp`: Hermes gateway 8644, dashboard 9119 listening (persistent)
- `ps aux | grep hermes`: gateway, dashboard, hermes_server.py MCP running

#### Curator
```bash
hermes curator status
```
```
curator: ENABLED
  runs:           34
  last run:       1h ago
  last summary:   auto: no changes; llm: skipped (consolidation off)
  last report:    /home/ae/.hermes/logs/curator/20260801-190136
  interval:       every 7d
  stale after:    30d unused
  archive after:  90d unused
  consolidate:    off (prune-only; LLM merge pass opt-in)

curator-managed skills: 105 total  (agent-created=72  bundled=33)
  active     68
  stale      37
  archived   0

unmanaged (no provenance marker): 374 total
  pre-dates marker    288
  foreground-created  86

least recently active (top 5):
  humanizer                                 activity=  2  use=  1  view=  1  patches=  0  last_activity=26d ago
  simplify-code                             activity=  2  use=  1  view=  1  patches=  0  last_activity=25d ago
  crypto-funding-arbitrage                  activity=  8  use=  2  view=  2  patches=  4  last_activity=24d ago
  android-production-hardening              activity= 24  use=  8  view=  8  patches=  8  last_activity=23d ago
  computer-use                              activity=  4  use=  2  view=  2  patches=  0  last_activity=23d ago

most active (top 5):
  hermes-group-monitoring                   activity=225  use= 97  view= 97  patches= 31  last_activity=4h ago
  website-parts-cloner                      activity=175  use= 57  view= 57  patches= 61  last_activity=8d ago
  aegntic-portfolio                         activity=146  use= 44  view= 42  patches= 60  last_activity=5d ago
  cloakbrowser                              activity=116  use= 41  view= 41  patches= 34  last_activity=1d ago
  cron-gbrain-monitor                       activity=106  use= 38  view= 38  patches= 30  last_activity=6h ago
```

#### Sync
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
- Account-level feature flag: `feature_enabled: false`, `logged_in: true` — not a local config issue
- `hermes sync now` returns "sync unavailable: not enabled for your account yet"

#### Indexer — STALE
```bash
cd /home/ae/AE/03_Vault/obsidian-indexer && python -m src.cli stats
```
```
=== Index Statistics ===
Total Projects:    200
Total Files:       87844
Shared Files:      4742
Duplicates Found:  104616

Type Distribution:
  project: 200

=== ReasoningBank ===
Experiences:       455420
Patterns Learned:  0
Strategies:        1
Avg Strategy Score: 1.0
```
```bash
ls -la /home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db
```
```
-rw-rw-r-- 1 ae ae 1060864 Jul  1 19:03 /home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db
```
- DB stale (mtime 2026-07-01, age 32 days). `.indexer-out/` empty between runs.
- `python -m src.indexer` also works (exit 0, no stdout). Both entry points valid.
- Watcher not running; no new content indexed since Jul 1.

#### gbrain — SYSTEMIC BLOCKER RECONFIRMED (5th consecutive run)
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
- **Confirmed on Linux 6.17.0-40-generic** (5 consecutive runs: 04:00, 12:00, 20:00, 23:00 on 2026-08-01 + 05:00 on 2026-08-02)
- `gbrain sync --skip-failed` DOES NOT skip — crashes with same PGLite WASM error. Cross-check with `gbrain doctor` required.
- gbrain-obsidian-sync watcher RUNNING (PID 2925, daemon since Jul20, interval 300s) — independent of CLI breakage. Watcher ≠ CLI functional.
- No gbrain serve processes (correct — exit 99 when no stdio consumer).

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

#### MCP Servers (Odysseus) — EXISTING, NO NEW SCAFFOLD NEEDED
```bash
ls -la /home/ae/AE/03_Vault/odysseus/mcp_servers/
```
```
total 160
drwxrwxr-x 1 ae ae   366 Aug  2 00:04 .
drwxrwxr-x 1 ae ae  1370 Aug  2 00:05 ..
-rw-rw-r-- 1 ae ae    22 Jul  2 05:16 __init__.py
drwxrwxr-x 1 ae ae   984 Aug  2 00:04 __pycache__
-rw-rw-r-- 1 ae ae 89063 Jun 14 05:14 email_server.py
-rw-rw-r-- 1 ae ae  6252 Aug  2 00:04 hermes_cron_server.py
-rw------- 1 ae ae  8567 Jul  2 17:05 hermes_server.py
-rw-rw-r-- 1 ae ae   250 Jul  2 05:14 hermes_server_wrapper.py
-rw-rw-r-- 1 ae ae  7019 Jun 14 05:14 image_gen_server.py
-rw-rw-r-- 1 ae ae  7936 Jun  4 04:44 memory_server.py
-rw-rw-r-- 1 ae ae  6545 Jun  4 04:44 rag_server.py
-rw-rw-r-- 1 ae ae  6100 Aug  1 07:03 vault_indexer_server.py
-rw-rw-r-- 1 ae ae  9557 Aug  1 01:09 vault_tools.py
```
```bash
ls -la /home/ae/AE/03_Vault/odysseus/mcp_manager.py
```
```
-rw-rw-r-- 1 ae ae  1954 Aug  2 00:05 /home/ae/AE/03_Vault/odysseus/mcp_manager.py
```
- All syntax verified: `python -m py_compile` passes for all 10 server files + mcp_manager.py
- mcp-builder assessment: existing servers well-structured, health endpoints wired, no new scaffold needed — extend existing
- `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py` does NOT exist (confirmed)

#### Rektdexter / Soldexter
```bash
ps aux | grep -E "(rektdexter|soldexter)"
```
```
(no processes)
```
- Both down across all 5 runs today — persistent, needs restart action
- soldexter is subsystem within rektdexter (agent/), not separate repo
- alpha-logs/ dirs present: 0-REKT-DCF, 2-SOLDEXTER, 1-ALPHA-EXITS, 3-ALPHA-EXEC, 4-ALPHA-PORTFOLIO, 5-ALPHA-PUBLIC

### Commands That Worked (This Run)
```bash
# Cron manual trigger
hermes cron run 7f73861eb19e --accept-hooks

# Curator detailed status
hermes curator status

# Indexer stats (cheap freshness check)
cd /home/ae/AE/03_Vault/obsidian-indexer && python -m src.cli stats

# gbrain health (only reliable check when PGLite broken)
gbrain doctor

# Monitoring status
hermes monitoring status

# MCP server syntax check (all pass)
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_servers/*.py
python -m py_compile /home/ae/AE/03_Vault/odysseus/mcp_manager.py

# Service discovery
ps aux | grep -E "(gbrain|rekt|sol|hermes)"
ss -tlnp
```

### Additional Corrections (from 05:00 run)
1. **Cron manual trigger**: `hermes cron run <job-id> --accept-hooks` works to force-run a scheduled job outside its schedule
2. **Curator stats**: 105 managed (68 active, 37 stale), 374 unmanaged — detailed breakdown available via `hermes curator status`
3. **Indexer stats format**: `python -m src.cli stats` returns structured output with ReasoningBank metrics (experiences=455420, patterns=0, strategies=1)
4. **gbrain sync --skip-failed with PGLite broken**: Does NOT "skip failed" — crashes with same WASM error. Must cross-check with `gbrain doctor`.
5. **Monitoring status**: Fully disabled at gateway level (health export off, OTLP not configured, OTel SDK not installed optional extra)
6. **MCP builder pivot confirmed 5th run**: Zero gaps across all runs — existing servers cover hermes, vault indexer, vault tools, memory, rag, email, image_gen with health endpoints
7. **Rektdexter/Soldexter persistent down**: 5 consecutive runs with no processes — restart action now overdue