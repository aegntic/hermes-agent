# G2 Loop Evidence — 2026-07-01 run

Context: cron `group2_loop` executed at 2026-07-01T15:00+10, workdir /home/ae/AE, loaded skills caveman + mcp-builder.

## Commands and outputs

1. Cron status
```
hermes cron list
# group2_loop active, hourly, last run 14:24 ok, next 16:00
```

2. gbrain sync
```
gbrain sync --skip-failed
# Already up to date.
```

3. gbrain doctor (key lines)
```
connection: Connected, 86213 pages
schema_version: Version 24 (latest: 24)
embeddings: 92% coverage, 40887 missing
sync_failures: 51 unacknowledged
graph_coverage: 0%
timeline: 0%
brain_score: 42/100
health score: 65/100
```

4. gbrain extract timeout
```
gbrain extract all --source db
# timed out after 120s under load
```

5. Indexer stats
```
cd /home/ae/AE/03_Vault/obsidian-indexer
python -m src.indexer stats
# Total Projects: 198
# Total Files: 86666
# Shared Files: 4739
# Duplicates Found: 96158
# DB: /home/ae/.local/obsidian_index.db, 85 MB, mtime 14:21
```

6. Odysseus / MCP prior art
```
/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py  (syntax OK)
/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py            (syntax OK)
```

7. Service status notes
- Multiple `gbrain serve` PIDs alive (2695300, 2817827, 2874558) but CLI still functional.
- No rektdexter/soldexter processes detected.
- No tmux session active.

## Learning

- gbrain v0.18.2 does NOT have `timeline-extract` or `link-extract`; use `gbrain extract timeline` / `gbrain extract links`.
- `gbrain extract all --source db` can time out on large brains; use separate subcommands or `--source fs`.
- Indexer can run silently; verify freshness via DB mtime, not log file.
- In cron context, do not use `send_message`; final response is auto-delivered.

---

# G2 Loop Evidence — 2026-07-01T21:00+10 run

Context: cron `group2_loop` executed at 2026-07-01T21:00+10, workdir /home/ae/AE, loaded skills caveman + mcp-builder.

## State snapshot

- `hermes cron list`: 5 active jobs, all last-run ok.
- `hermes curator status`: active, last run 10h ago, 53/57 skills active.
- `tmux list-sessions`: none.
- `ss -tlnp`: no gbrain listener.
- `pgrep -af 'gbrain serve'`: 4 zombie PIDs; killed.

## gbrain

```
gbrain --version  # gbrain 0.18.2
gbrain list       # PGLite failed to initialize its WASM runtime
```

Systemic PGLite WASM crash confirmed. ALL CLI operations (`list`, `serve`, `sync`, `doctor`) fail with:

```
PGLite failed to initialize its WASM runtime.
  This is most commonly the macOS 26.3 WASM bug: https://github.com/garrytan/gbrain/issues/223
  Run `gbrain doctor` for a full diagnosis.
  Original error: Aborted(). Build with -sASSERTIONS for more info.
```

`gbrain doctor` still warns of 51 unacknowledged sync failures, but connection check also fails (filesystem checks only).

## Indexer

Entry point confusion: `python -m src.indexer` does nothing (no `__main__`). The actual CLI is:

```bash
cd /home/ae/AE/03_Vault/obsidian-indexer
.venv/bin/python -m src.cli index --vault /home/ae/AE/03_Vault --output /home/ae/AE/03_Vault/obsidian-indexer/config --write
```

Result:

```
Projects: 6
Files: 3805
Duplicates: 112
Errors: 0
Elapsed: 158s
Redactions: 1094
Encoding issues: 2
```

DB path: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db`.

## MCP-builder pivot

- Odysseus prior art exists:
  - `/home/ae/AE/03_Vault/odysseus/mcp_servers/hermes_server.py`
  - `/home/ae/AE/03_Vault/odysseus/src/mcp_manager.py`
- `hermes_server.py` was already updated to detect `_gbrain_pg_lite_broken()` and degrade gracefully.
- Syntax verified via `python -m py_compile mcp_servers/hermes_server.py`.
- Committed: `chore: sync hermes_server health check with gbrain PGLite broken`.

## Odysseus git state

`git pull` failed due to divergent branches + unstaged local changes. Resolution was to commit local MCP health-check fix before attempting merge.

## Takeaways for the loop

1. When `gbrain list` crashes with PGLite WASM error, do not retry; mark as systemic blocker and continue without gbrain.
2. Kill gbrain serve zombies only when they are present and blocking; after killing, do not bother restarting if the CLI itself is broken.
3. Use `python -m src.cli` for the obsidian-indexer when available; if only `python -m src.indexer` exists, a no-argument run still refreshes the DB. Verify freshness via DB mtime, not log output.
4. `gbrain sync --skip-failed` is NOT a reliable health signal: it may report "Already up to date." while `doctor` still lists sync failures, and it will abort with the PGLite WASM error when the runtime is broken. Always cross-check with `gbrain doctor` and treat sync abort as confirmation of the blocker.
5. In monitor context, the MCP-builder pivot is a local scaffold check, not a remote build.
