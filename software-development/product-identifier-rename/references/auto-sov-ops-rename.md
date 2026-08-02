# auto-sov-ops rename map (was sovereign-operator)

## Paths

| Old | New |
|-----|-----|
| `/home/ae/AE/01_Laboratory/sovereign-operator` | `.../auto-sov-ops` |
| `obsidian-indexer/src/sovereign_operator` | `src/auto_sov_ops` |
| `obsidian-indexer/kit/src/sovereign_operator` | `kit/src/auto_sov_ops` |
| `config/sovereign-operator.db` | `config/auto-sov-ops.db` |
| `tmp/sovereign-operator` | `tmp/auto-sov-ops` |
| `~/.factory/missions/sovereign-operator-inventory.md` | `auto-sov-ops-inventory.md` |
| git remote `aegntic/sovereign-operator` (local only) | `aegntic/auto-sov-ops` |

## Token map

- kebab: `sovereign-operator` → `auto-sov-ops`
- snake: `sovereign_operator` → `auto_sov_ops`
- title: `Sovereign Operator` → `Auto Sov Ops`
- screaming space: `SOVEREIGN OPERATOR` → `AUTO SOV OPS`
- handle: `@sovereignoperator` → `@autosovops`

## Skipped by design

- Hermes cron historical `output/**` and rotated logs
- Factory mission evidence `*.log` under old path strings
- Live R2 bucket / CF worker rename (strings updated in config; infra may still be old names until explicitly migrated)

## Smoke

```bash
cd /home/ae/AE/03_Vault/obsidian-indexer
python3 -c "from src.auto_sov_ops.db import DEFAULT_DB_PATH; print(DEFAULT_DB_PATH.exists())"
```
