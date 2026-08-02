---
name: uv-python-install
category: devops
description: Install single-file Python tools with uv when system pip is blocked or upstream install instructions are broken.
---

# uv-python-install

Install single-file or minimal-dependency Python tools with uv when system pip is blocked by PEP 668 or when upstream README/install instructions are outdated or missing files.

## Triggers
- System Python refuses pip installs ("externally-managed-environment")
- Target repo ships a single .py file + outdated or missing requirements.txt
- User explicitly requests "use uv"

## Standard flow
1. Clean previous attempts: rm -rf target dirs
2. Shallow clone: git clone --depth 1 <repo>
3. Create isolated venv: uv venv <venv-path>
4. Install only the real runtime deps (inspect imports, ignore broken requirements.txt)
5. Verify import with PYTHONPATH pointing at the clone root
6. Do not stop until the verification command prints the expected success token

## Pitfalls
- Never trust README "pip install -r requirements.txt" when the file 404s on raw.githubusercontent
- requirements.txt is frequently absent even when the README claims it exists
- Single-file modules require PYTHONPATH or direct placement; uv venv alone is not enough
- Long foreground commands will timeout; background + notify_on_complete is mandatory for any clone+install sequence
- **uv schema failures on leaf deps**: `uv pip install -e .` can fail on packages with broken `pyproject.toml` (e.g. `zigzag` pulled by `smartmoneyconcepts`: invalid `Cython>=^0.29` + missing `project.name`). Do not abandon uv. Workaround:
  1. Emit project deps minus the bad package: parse `pyproject.toml` dependencies, drop the offender, write `/tmp/deps.txt`
  2. `uv pip install -r /tmp/deps.txt && uv pip install -e . --no-deps`
  3. Install the optional/leaf package with classic pip inside the venv: `uv pip install pip && .venv/bin/pip install smartmoneyconcepts` (pip is more tolerant of broken metadata; newer wheels may drop the bad transitive dep entirely)
- Prefer `uv venv` + `uv pip install` over `python -m venv` + bare `pip` when the user asks for uv/astral

## Verification
The final command must return the literal success token ("ok" or equivalent) from the import test. Anything less and the turn is not finished.

## References
- references/broken-requirements-pattern.md — session transcript and exact command that succeeded for greyhat wrapper
- references/uv-schema-leaf-dep-bypass.md — smartmoneyconcepts/zigzag schema failure + uv/pip hybrid install
