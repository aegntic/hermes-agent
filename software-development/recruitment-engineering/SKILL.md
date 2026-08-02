---
name: recruitment-engineering
description: Compound engineering patterns for the autonomous recruitment desk — dual-stream workflows (assignment hunting + candidate sourcing), case scaffolding, CRM graph validation, live SMTP gates, and CloakBrowser credential automation.
tags: [recruitment, compound-engineering, osint, crm, automation]
---

# Recruitment Engineering Patterns

## Mission Context
This workspace runs an autonomous recruitment desk. Revenue comes from two streams:
- **Stream A (Assignment Hunting)**: Scan job boards → identify hiring managers → discover contacts → queue outreach → win assignment
- **Stream B (Candidate Sourcing)**: Write job ad → source candidates → discover contacts → screen → pitch → deliver resumes

Both streams share the OSINT engine (nexfil, sn0int, social-analyzer, LeakSearch) and the CRM (`tools/recruit_engine/`).

## Case Scaffolding (`toolkit/`)

### Template Types
```bash
# Default OSINT case
toolkit/bin/new-case "Investigation Title"

# Stream A: assignment hunting
toolkit/bin/new-case --type assignment-hunt "Acme Sales Lead Hunt"

# Stream B: candidate sourcing
toolkit/bin/new-case --type candidate-search "Senior Rust Engineer Search"
```

### Verification Gates
Every case must pass:
```bash
# Basic structure + OPSEC
toolkit/bin/verify-phase

# Strict: requires artifact + non-empty entity-model
toolkit/bin/verify-phase --strict
```

### Directory Structure (mandatory)
```
cases/YYYY-MM-DD-slug/
├── scope/investigation-scope.md      # ROE, targets, out-of-scope
├── entities/entity-model.md          # Living entity registry (tables + YAML)
├── logs/compound-run-log.md          # Phase entries with "## Phase N: NAME"
├── verification/phase-checklist.md   # Universal + phase-specific checks
├── artifacts/                        # Produced artifacts (required for --strict)
├── reports/                          # Interim/final reports
├── raw/<tool>/                       # Raw tool outputs (gitignored subdirs)
├── evidence/                         # Visual evidence (faces/ gitignored)
├── graph/                            # Graph exports (.dot, .json)
└── .gitignore                        # Covers: creds/ pii/ faces/ *.pem *.env secrets/
```

### Recruitment-specific artifacts (seeded in templates)
- `assignment-hunt/artifacts/assignment-brief.md`
- `candidate-search/artifacts/position-brief.md`

## CRM (`tools/recruit_engine/`)

### Key Commands
```bash
# Database
recruit crm init

# Stream A
recruit crm add-company --name "Acme" --domain acme.com --sector fintech
recruit crm add-person --name "Jane Doe" --role-type hiring_manager --company-id 1
recruit crm add-assignment --company-id 1 --title "Senior Dev" --hiring-manager 1
recruit crm set-hiring-manager --assignment-id 1 --person-id 2
recruit crm transition-assignment --assignment-id 1 --status won

# Stream B
recruit crm add-person --name "Candidate" --role-type candidate --company-id 1
recruit crm link-candidate --person-id 3 --assignment-id 1 --match-score 0.85
recruit crm update-candidate --candidate-id 1 --status screened

# Outreach
recruit draft --template hiring_manager_pitch --person 2 --role "Senior Dev" --company "Acme" --sender "Alex"
recruit send --outreach 1 --confirm  # requires smtp_config.json

# Export graph for cross-flow validation
recruit crm export > graph.json
```

### Graph Validation (CROSS-009 / CROSS-012)
```python
# CROSS-009: assignment-hunt case holds CRM export artifact + passes verify-phase --strict
# CROSS-012: Stream A→B handoff graph is coherent
#   company → assignment → hiring_manager (won)
#                ↘ candidate → contact → outreach_draft
```

### Live SMTP Validation
- `smtp_config.json` (gitignored) with throwaway Gmail App Password
- Tests in `tests/integration/test_live_send_smtp.py`:
  - VAL-OUT-011: send success → status=sent, sent_at, outreach_sent audit
  - VAL-OUT-012: send failure → status=failed, error, outreach_send_failed audit
  - VAL-OUT-015: exactly one outcome audit row per send

```bash
# Run live SMTP tests (requires smtp_config.json)
RECRUIT_SMTP_CONFIG_PATH=/path/to/smtp_config.json uv run pytest tests/integration/test_live_send_smtp.py -v
```

## CloakBrowser Credential Automation
For creating Gmail App Passwords, see `cloakbrowser` skill → `references/gmail-app-password-automation.md`.

Key pattern:
```bash
export SMTP_USER="your@gmail.com"
export SMTP_PASS="xxxx xxxx xxxx xxxx"
python3 scripts/write_smtp_config.py
```

## Cross-flow Evidence Scripts
Location: `.factory/missions/<id>/evidence/cross-flows-standalone/`
- `prove-cross-009.sh` — assignment-hunt case + CRM export → verify-phase --strict
- `prove-cross-012.sh` — end-to-end Stream A→B CRM handoff with graph assertions

Run standalone (create their own DB, clean up after).

## Validation State
- Track assertions in `validation-state.json` (status: passed/pending/blocked)
- Map features → assertions in `features.json` (fulfills: [])
- Update script: `update_validation_state.py` (idempotent, flips pending→passed for completed features)

## References
- `references/dual-stream-workflow.md` — Stream A/B detailed phases
- `references/cross-flow-validation.md` — CROSS-009/012 evidence patterns
- `references/live-smtp-gates.md` — VAL-OUT-011/012/015 test internals