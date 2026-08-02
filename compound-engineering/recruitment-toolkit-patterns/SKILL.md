---
name: recruitment-toolkit-patterns
description: Reusable patterns for the recruitment & contact-discovery engine, toolkit case scaffolding, cross-flow verification, and agent-native CLI wrapper. Use when building or maintaining the recruitment engine (CRM, contact discovery, outreach, ads), toolkit multi-template cases, cross-flow proofs, or recruit-agent CLI.
category: compound-engineering
---

# Recruitment & Toolkit Patterns

Umbrella skill capturing reusable patterns from the recruitment engine, toolkit case scaffolding, cross-flow verification, and agent-native CLI wrapper. Add reference files here for session-specific detail.

## Covered Patterns

- **Multi-template case scaffolding** — `new-case --type assignment-hunt|candidate-search`
- **Recruitment CRM** — companies, persons, contacts, assignments, candidates, outreach_log
- **Contact discovery** — email pattern inference, MX validation, provider aggregation
- **Outreach pipeline** — draft → gate → send (human-gated, SMTP-backed)
- **Job ad workflow** — parse PD → write ad → pre-fill board → human post
- **Cross-flow verification** — CROSS-009 (case + CRM export), CROSS-012 (Stream A→B graph)
- **SMTP live validation** — env vars → gitignored json → live Gmail SMTP
- **recruit-agent CLI** — JSON in/out, flag parsing, dispatch table pattern
- **verify-phase arithmetic fix** — `((ERRORS++))` → `ERRORS=$((ERRORS + 1))` for `set -e` safety

## Reference Files

See `references/` for session-specific detail:
- `references/recruitment-engine-patterns.md` — core engine patterns
- `references/toolkit-multi-template.md` — case scaffolding
- `references/cross-flow-proofs.md` — CROSS-009/012 scripts
- `references/smtp-live-validation.md` — SMTP setup & testing
- `references/recruit-agent-cli-pattern.md` — agent-native wrapper
- `references/verify-phase-fix.md` — arithmetic bug fix

## Template Files

See `templates/` for starter files:
- `templates/assignment-hunt-scope.md` — Stream A scope template
- `templates/candidate-search-scope.md` — Stream B scope template
- `templates/recruit-agent-wrapper.py` — CLI wrapper starter

## Scripts

See `scripts/` for reusable verification:
- `scripts/verify-cross-009.sh` — case + CRM export proof
- `scripts/verify-cross-012.sh` — Stream A→B graph proof
- `scripts/write_smtp_config.py` — SMTP config writer