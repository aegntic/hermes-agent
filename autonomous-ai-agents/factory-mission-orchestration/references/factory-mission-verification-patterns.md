# Factory Mission Verification Patterns

Patterns and scripts for verifying Factory mission deliverables, especially for the recruitment engine templates milestone.

## Verification Checklist for Templates Milestone

When a mission involves case template creation (`toolkit/templates/`), verify:

1. **Template flag works**: `new-case --type <type>` accepts valid types, rejects invalid, defaults to `case`
2. **Required files exist**: Each template has `scope/investigation-scope.md`, `entities/entity-model.md`, `logs/compound-run-log.md` (with Phase section), `verification/phase-checklist.md`
3. **Required dirs exist**: `reports/`, `artifacts/`, `raw/`, `evidence/`, `graph/`
4. **OPSEC .gitignore covers all 6 patterns**: `creds/`, `pii/`, `faces/`, `*.pem`, `*.env`, `secrets/`
5. **Seeded artifact for strict mode**: Each template seeds a recruitment-specific artifact in `artifacts/` (e.g., `assignment-brief.md`, `position-brief.md`) so `verify-phase --strict` passes immediately
6. **verify-phase passes**: Both basic and `--strict` mode for each new template type
7. **Default behavior preserved**: Bare `new-case` still works with original case template

## Cross-Flow Proof Scripts

For missions requiring engine ↔ toolkit integration proof:

### CROSS-009: CLI artifact import into case
```bash
# Creates assignment-hunt case, copies CRM export, runs verify-phase --strict
evidence/cross-flows-standalone/prove-cross-009.sh
```

### CROSS-012: Stream A→B handoff graph
```bash
# Full CRM lifecycle: company → assignment → HM → won → candidate → contact → draft
evidence/cross-flows-standalone/prove-cross-012.sh
```

## validation-state.json Update Pattern

Only flip assertions from `pending` to `passed` when:
- Source feature(s) in `features.json` are `completed`
- Proof scripts execute successfully
- Use idempotent update script (safe to re-run)

```python
# update_validation_state.py pattern
TARGETS = ["VAL-TPL-001..013", "VAL-CROSS-009", "VAL-CROSS-012"]
# Only update if current status == "pending" && all source features == "completed"
```

## features.json Status Sync

When a milestone completes, also mark its validator features as `completed`:
- `scrutiny-validator-<milestone>`
- `user-testing-validator-<milestone>`

## Engine Health Checks

Always run before declaring milestone complete:
```bash
cd tools/recruit_engine && uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

## Delegation Fallback Pattern

When `delegate_task` fails due to provider spending limits (Grok credits exhausted):
1. Don't wait — execute the work directly in parallel workstreams
2. Document what would have been delegated in `OVERVIEW-UPDATE.md`
3. Note the provider error in the mission log

## AGENTS.md Update Pattern

When templates are added:
- Update "Active builds" → toolkit "Next useful action" to reference new templates
- Update "Needs work" to reflect current state (remove completed items, update remaining)

## Evidence Collection

For each VAL-CROSS assertion, produce:
- `<assertion>.json` — machine-readable evidence
- `<assertion>.log` — human-readable execution log
- Store in `evidence/cross-flows-standalone/`

## Session Artifacts Created This Mission

- `prove-cross-009.sh` / `CROSS-009.json` / `CROSS-009.log`
- `prove-cross-012.sh` / `CROSS-012.json` / `CROSS-012.log`
- `update_validation_state.py` (idempotent)
- `OVERVIEW-UPDATE.md` (mission summary)