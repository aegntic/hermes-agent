# Toolkit Multi-Template Case Scaffolding

## `new-case --type` Flag

```bash
toolkit/bin/new-case --type <case|assignment-hunt|candidate-search> "Title"
```

- Default type: `case` (backward compatible)
- Invalid type → clear error, creates nothing
- Selects template from `toolkit/templates/<type>/`

## Template Structure (all types)

Required directories:
```
scope/
entities/
logs/
reports/
verification/
artifacts/
evidence/{screenshots,captures}/
raw/{bbot,social-analyzer,leaksearch,nexfil,sn0int,aidr,other}/
graph/
```

Required files (verified by `verify-phase`):
- `scope/investigation-scope.md` — ROE, targets, out-of-scope, phase plan
- `entities/entity-model.md` — living entity tables + YAML block
- `logs/compound-run-log.md` — at least one `## Phase N: NAME` section
- `verification/phase-checklist.md` — universal + phase-specific checks
- `.gitignore` — covers: creds/, pii/, faces/, *.pem, *.env, secrets/, raw/*/ (per-tool)

## assignment-hunt Template (Stream A)

Purpose: Find hiring managers, win assignments

Key files:
- `README.md` — Stream A workflow, phase flow: INIT → SCAN → IDENTIFY → DISCOVER → DRAFT → QUEUE → CLOSE
- `scope/investigation-scope.md` — Sector, role type, target companies, hiring manager table, job boards
- `entities/entity-model.md` — Tables: Companies, Job Listings, Persons/Hiring Managers, Contacts, Assignments, Outreach Log, Relationships
- `artifacts/assignment-brief.md` — Starter artifact so `verify-phase --strict` passes immediately

## candidate-search Template (Stream B)

Purpose: Source candidates, fill roles

Key files:
- `README.md` — Stream B workflow, phase flow: INIT → AD → SOURCE → DISCOVER → SCREEN → PITCH → DELIVER → CLOSE
- `scope/investigation-scope.md` — Position, client, salary band, must-haves, source channels, candidate table
- `entities/entity-model.md` — Tables: Client/Company, Assignment/Role, Candidates, Contacts, Outreach Log, Relationships
- `artifacts/position-brief.md` — Starter artifact for strict verification

## Placeholder Substitution

Templates support: `{{CASE_SLUG}}`, `{{CASE_TITLE}}`, `{{CASE_DATE}}`, `{{CREATED}}`, `{{WORKSPACE}}`

Applied to: `*.md`, `*.txt`, `*.sh`, `.gitignore`, `README*`

## Verification

```bash
# Basic
toolkit/bin/verify-phase

# Strict (fails on warnings)
toolkit/bin/verify-phase --strict

# Checks: structure, OPSEC (.gitignore patterns), artifact existence, entity-model non-empty, compound-run-log has Phase section, scope has ROE
```

## Creating New Template Types

1. `mkdir -p toolkit/templates/<new-type>/`
2. Copy scaffold from `toolkit/templates/case/`
3. Tailor scope/entity/readme for workflow
4. Seed at least one non-.gitkeep artifact in `artifacts/`
5. Ensure `.gitignore` covers all 6 required patterns
6. Test: `new-case --type <new-type> "Test"` → `verify-phase --strict` passes