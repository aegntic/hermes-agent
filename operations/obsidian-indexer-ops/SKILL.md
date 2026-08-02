---
name: obsidian-indexer-ops
description: Operational notes, troubleshooting, and runbook for the Obsidian Vault indexer under the caveman/Hermes-G2 monitor loop. Covers Python 3.11 regressions, command-line entry points, and verification.
---

# Obsidian Indexer Operations

## Run Command

```bash
cd /home/ae/AE/03_Vault/obsidian-indexer
python -m src.cli index --vault /home/ae/ObsidianVault --db config/auto-sov-ops.db --write
```

Do not use `python -m src.indexer` or an `ObsidianIndexer` class — neither exists.

## Python 3.11 Regression: `Path.walk()`

**Symptom:**
```
AttributeError: 'PosixPath' object has no attribute 'walk'
```

`pathlib.Path.walk()` was added in Python 3.12. The active venv runs Python 3.11.14.

**Fix:**
In `src/indexer.py`:
1. Add `import os`
2. Replace in `_walk_files`:

```python
for dirpath, dirnames, filenames in os.walk(root):
    dirnames[:] = [d for d in dirnames if d not in self.config.ignore_patterns
                   and not d.startswith(".")]
    for fname in filenames:
        yield Path(dirpath) / fname
```

## Verification

```bash
python -m py_compile src/indexer.py src/cli.py
python -m src.cli index --vault /home/ae/ObsidianVault --db config/auto-sov-ops.db --write
```

Expected: 1 project, 345 files, 0 errors.

## Pitfalls

- `.indexer-out/` is typically empty between runs; do not rely on it for freshness.
- Check DB freshness with `ls -la config/auto-sov-ops.db`.
- Encoding warnings during indexing are normal and can be ignored.
