# gbrain PGLite WASM Runtime Bug

## Observed: 2026-06-08

**Version affected:** gbrain 0.18.2  
**Platforms:** macOS 26.3 (original), Linux 6.x kernels (observed on 6.17.0-35-generic)

## Error

```
PGLite failed to initialize its WASM runtime.
  This is most commonly the macOS 26.3 WASM bug: https://github.com/garrytan/gbrain/issues/223
  Run `gbrain doctor` for a full diagnosis.
  Original error: Aborted(). Build with -sASSERTIONS for more info.
```

## Impact

- ALL gbrain CLI operations fail: `serve`, `list`, `search`, `sync --once`, `config list`, `timeline-add`
- `gbrain doctor` also crashes with same error
- gbrain-obsidian-sync watcher (separate process) may still run cycles independently

## Detection

1. Run `gbrain --version` — succeeds (version check doesn't init PGLite)
2. Run `gbrain list` or `gbrain serve` — crashes with PGLite error
3. Check `pgrep -f 'gbrain serve'` vs `ss -tlnp | grep gbrain` — zero sockets = zombie or crash

## Resolution

- No known workaround at gbrain level
- Upstream fix needed (garrytan/gbrain#223) or downgrade to pre-PGLite version
- Do NOT retry in cron loops — wastes tokens and time
- Report as systemic blocker, skip gbrain operations, continue with other tasks

## Reference

- Upstream issue: https://github.com/garrytan/gbrain/issues/223
- First seen: 2026-06-08 in G2 monitor cron
