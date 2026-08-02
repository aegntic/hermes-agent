# uv schema leaf-dep bypass (smartmoneyconcepts / zigzag)

## Failure
```
uv pip install -e .
× Failed to download and build `zigzag==0.3.2`
pyproject.toml does not match the required schema
... Cython>=^0.29 ... expected version to start with a number
help: vibe-trading-ai → smartmoneyconcepts → zigzag
```

## Fix used on Vibe-Trading (2026-07-16)
```bash
# 1) all project deps except smartmoneyconcepts
python3 - <<'PY' > /tmp/vibe-deps.txt
import tomllib
from pathlib import Path
deps = tomllib.loads(Path('pyproject.toml').read_text())['project']['dependencies']
for d in deps:
    if d.lower().startswith('smartmoneyconcepts'):
        continue
    print(d)
PY

uv venv .venv --python 3.13
uv pip install -r /tmp/vibe-deps.txt
uv pip install -e . --no-deps
uv pip install pip setuptools wheel

# 2) SMC via classic pip (wheel 0.0.27 pulled numba, not zigzag)
.venv/bin/pip install 'smartmoneyconcepts>=0.0.1'
```

## Notes
- SMC is only needed for the Smart Money Concepts skill; app still launches without it.
- Always verify with `PYTHONPATH=agent .venv/bin/python -c 'import cli, api_server'` (or the installed `.venv/bin/vibe-trading`) — bare `import cli` can hit another tool's `cli` on `PYTHONPATH`/sys.path (Hermes agent).
