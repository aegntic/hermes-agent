# uv install + smartmoneyconcepts / zigzag

## Failure

```
uv pip install -e .
# Failed to download and build zigzag==0.3.2
# pyproject.toml does not match the required schema
# Cython>=^0.29  (caret not valid for uv's TOML schema)
```

`smartmoneyconcepts` pulls `zigzag`, whose metadata breaks **uv**'s strict parse. Classic **pip** still installs newer wheels of `smartmoneyconcepts` without needing zigzag sdist build (0.0.27 path observed).

## Fix (do not "uv is broken" as a rule)

1. Strip `smartmoneyconcepts` from project deps list → `uv pip install -r`
2. `uv pip install -e . --no-deps`
3. `.venv/bin/pip install 'smartmoneyconcepts>=0.0.1'`

SMC skill is optional; app core runs without it if step 3 fails.
