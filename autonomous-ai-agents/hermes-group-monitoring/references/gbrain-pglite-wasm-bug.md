# gbrain PGLite WASM Runtime Crash — Reference

## Error Signature
```
PGLite failed to initialize its WASM runtime.
  This is most commonly the macOS 26.3 WASM bug: https://github.com/garrytan/gbrain/issues/223
  Run `gbrain doctor` for a full diagnosis.
  Original error: Aborted(). Build with -sASSERTIONS for more info.
```

## Affected Operations
ALL gbrain CLI commands fail: `serve`, `list`, `sync`, `config`, `doctor`, `get`, `timeline-add`, `search`.

## Environment
- Originally documented: macOS 26.3 (garrytan/gbrain#223)
- Also observed: Linux 6.x kernels (Ubuntu 24.04, kernel 6.17.0-40-generic)
- gbrain version: v0.18.2+

## Detection
```bash
# Quick probe — returns 0 if broken, 1 if OK
gbrain list --limit 1 2>&1 | grep -q "PGLite failed to initialize its WASM runtime"
```

## Behavior in Cron/Automated Contexts
- `gbrain serve` starts, prints "Starting GBrain MCP server (stdio)...", then exits code 99 within seconds
- Exit 99 = no stdio consumer attached (expected in cron), NOT a crash
- Do NOT treat exit 99 as failure; check `gbrain doctor` for actual DB health

## Workaround
None. No gbrain operations possible until upstream fix.
- Report: "gbrain PGLite WASM = systemic blocker"
- Skip all gbrain-dependent steps
- Fall back to local artifacts: alpha-logs, obsidian-alpha-vault, vault-indexer DB
- Fix requires: upstream gbrain update or downgrade to pre-PGLite version

## Related Pitfalls
- gbrain-obsidian-sync watcher (PID running `gbrain-obsidian-sync --watch`) may still complete cycles and write logs even when gbrain CLI is broken — don't confuse "sync watcher progressing" with "gbrain CLI functional"
- gbrain serve HTTP `/health` endpoint may return 200 while CLI crashes — always probe CLI directly
- Under embed pressure (gbrain embed --stale with 10GB+ RSS), list/search may hang — use timeout 5-10s or skip

## Indexer DB Path
Vault indexer DB: `/home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db`
Check freshness: `ls -la /home/ae/AE/03_Vault/obsidian-indexer/config/auto-sov-ops.db`

## Sync Status
`hermes sync now` → "sync unavailable: not enabled for your account yet." Requires org setup.

## MCP Scaffold (2026-08-01)
Location: `/home/ae/AE/03_Vault/odysseus/mcp_servers/`
- `hermes_server.py` — 6 tools
- `vault_indexer_server.py` — 5 tools (health, list, get, search, logs)
- `mcp_manager.py` — probes both via stdio MCP client
Verify: `cd /home/ae/AE/03_Vault/odysseus && python mcp_manager.py`