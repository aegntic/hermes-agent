# Recruitment Engine Core Patterns

## CRM Data Model (SQLModel)

Tables: `company`, `person`, `contact`, `assignment`, `candidate`, `outreach_log`, `template`, `activity_log`

Key conventions:
- `company`: name, domain, sector, location, url, confidence, source
- `person`: name, headline, current_role, company_id (FK), role_type (hiring_manager|candidate|unknown), confidence, sources (JSON), evidence_refs (JSON), metadata (JSON)
- `contact`: person_id (FK), kind (email|phone), value, status (verified|probable|unverified), confidence, source, evidence_refs (JSON), verification (JSON) — UNIQUE(person_id, kind, value)
- `assignment`: company_id (FK), title, hiring_manager_person_id (FK), status (prospect|contacted|won|lost), notes
- `candidate`: person_id (FK), assignment_id (FK), match_score (0.0-1.0), screen_notes, status (sourced|screened|pitched|submitted|rejected) — UNIQUE(person_id, assignment_id)
- `outreach_log`: person_id (FK), assignment_id (FK), template_name, subject, body, status (draft|sent|failed|blocked), to_addr, sent_at, error, created_at
- `activity_log`: event, entity_type, entity_id, data (JSON), ts, level

## Contact Discovery Flow

1. **Email pattern inference** — given full_name + domain, generate candidates: first.last, flast, first, f.last, last.first, etc.
2. **MX validation** — dnspython cached per domain
3. **Deliverability check** — email-validator library
4. **Provider aggregation** — holehe, leaksearch, nexfil, serp, sherlock, social-analyzer
5. **Ranking** — confidence 0.0-1.0, verification dict per candidate

## Outreach Pipeline

1. **Draft** — `recruit draft` renders template against person+assignment → outreach_log row (status=draft), resolves to_addr from person's best email contact
2. **Gate** — `recruit send --dry-run` renders dry-run; `recruit send --confirm` requires `y` input
3. **Send** — SMTP via `send_outreach()`, updates status=sent|failed, sent_at, error; emits activity_log (outreach_sent|outreach_send_failed)
4. **Audit** — every mutating operation appends to activity_log

## Job Ad Workflow

1. **Parse PD** — `recruit ad parse` reads position description (file or stdin) → structured JSON (title, company, location, must_haves, nice_to_haves, responsibilities, comp)
2. **Write** — `recruit ad write` renders parsed JSON → sharp ad copy (AEGIS voice: blunt, contractions, no corporate preamble)
3. **Post** — `recruit ad post --url <board> --dry-run` pre-fills board via Playwright; `--confirm` opens browser for human approval

## Idempotency & Fail-Closed

- `add_company`, `add_person` — idempotent on name (company) or name+company (person)
- `add_contact` — UNIQUE(person_id, kind, value); return existing on duplicate
- `link_candidate` — UNIQUE(person_id, assignment_id); return existing on duplicate
- All FK references fail closed (non-zero exit, no row on broken FK)
- Confidence bounds 0.0-1.0 enforced
- Enum validation on kind, status, role_type, assignment status, candidate status

## Export & Audit

- `recruit crm export` → JSON with top-level arrays: persons, accounts, assignments, candidates, emails, domains, credentials, outreach_log, activity_log
- Includes confidence, sources, evidence_refs, verification where applicable
- `activity_log` captures every mutating op with ts, event, entity_type, entity_id, data