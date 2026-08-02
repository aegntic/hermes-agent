---
name: product-identifier-rename
description: "Bulk-rename a product identifier across repos, Python packages, DBs, env, skills, and harness configs. Use when user says rename X to Y, rebrand all instances, or update every reference to an old product name."
version: "1.0.0"
author: "Session-derived"
tags: ["rename", "rebrand", "refactor", "bulk-replace", "identity"]
trigger_patterns:
  - "rename to"
  - "update all instances"
  - "rebrand"
  - "rename all references"
---

# Product Identifier Rename

Class-level procedure for renaming a product string everywhere it matters, without half-migrating paths vs imports vs cloud names.

## Naming map (always define first)

| Form | Example old → new |
|------|-------------------|
| Dir / repo / CLI slug | `sovereign-operator` → `auto-sov-ops` |
| Python package / logger | `sovereign_operator` → `auto_sov_ops` |
| Display title | `Sovereign Operator` → `Auto Sov Ops` |
| Type / class | `SovereignOperator` → `AutoSovOps` |
| Env / const | `SOVEREIGN_OPERATOR` → `AUTO_SOV_OPS` |
| Compact handle | `@sovereignoperator` → `@autosovops` |

User gives one target slug (`auto-sov-ops`) → derive the table before any replace.

## Replacement order (mandatory)

Longer / more specific tokens first so partial clobber never happens:

1. `SovereignOperator` / CamelCase type
2. `SOVEREIGN_OPERATOR` / SCREAMING
3. `sovereign_operator` / snake
4. `sovereign-operator` / kebab
5. `Sovereign Operator` / title
6. Compact handle if distinct (`@sovereignoperator`)

## Scope discovery

1. Known roots (from session / memory) + `find` maxdepth limited under AE / hermes / factory
2. `rg -l` for all forms under code roots
3. Classify hits:
   - **Live code/config** — rewrite
   - **Paths/dirs/files** — rename after content rewrite
   - **Historical logs / cron output / evidence** — skip by default
   - **Cloud resources** (R2 bucket, CF worker name, live domain, GitHub remote name) — list separately; local string change ≠ infra rename

## Execution order

1. Backup or rely on git for tracked trees; for untracked env, copy `*.bak.<ts>` before edit
2. Content replace in live trees (skip `.git`, `__pycache__`, binaries, `*.db` content)
3. Rename files/dirs **longest path first** (children before parents)
4. Update git remote URL locally if repo rename requested (`git remote set-url`); `gh repo rename` only if user wants remote rename
5. Clear stale `__pycache__` under old package names if any remain
6. Smoke: import new package path; `DEFAULT_DB_PATH` / env paths resolve; `rg` shows zero hits in live roots

## os.walk pitfall

`topdown=False` makes pruning `dirnames` **ineffective** — walk enters `.git` and can rename branch refs. Prefer:

- `topdown=True` + prune `.git` / `__pycache__` / `node_modules`, **or**
- Explicit path list of known rename targets only

## Local vs cloud

| Local (do in rename task) | Cloud (report; do only if user asks) |
|---------------------------|--------------------------------------|
| Source imports, tests, docs | Real R2 bucket name |
| `config/*.db` filename | Deployed Cloudflare worker name |
| `.env` path values | Public domain DNS |
| Hermes skills / Factory mission titles | GitHub repo name on origin |
| Session path folders under `~/.factory/sessions` | |

Changing `.env` `R2_BUCKET_NAME=` without renaming the bucket breaks deploys — call it out.

## Verification

```bash
# zero live hits
rg -n -i 'OLD_KEBAB|OLD_SNAKE' LIVE_ROOTS --glob '!**/.git/**' --glob '!**/__pycache__/**'

# import / path smoke (Python example)
python -c "from src.NEW_SNAKE.db import DEFAULT_DB_PATH; print(DEFAULT_DB_PATH, DEFAULT_DB_PATH.exists())"
```

## Example (2026-07-15)

`sovereign-operator` → `auto-sov-ops`:

- Lab: `/home/ae/AE/01_Laboratory/auto-sov-ops`
- Package: `obsidian-indexer/src/auto_sov_ops`
- DB: `config/auto-sov-ops.db`
- Also: kit package, tmp dir, factory mission, hermes skill text, local git remote URL

See `references/auto-sov-ops-rename.md` for the concrete map.

## Related

- `project-identity-audit` — audit/manifest first when rebrand needs human review before writes
- `autonomous-cash-os` — product class that owned auto-sov-ops lineage
- `obsidian-indexer-ops` — ops runbook for the indexer host of `auto_sov_ops`
