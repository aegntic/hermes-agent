# Assignment Hunt Scope Template

**Case:** {{CASE_SLUG}}
**Date Opened:** {{CASE_DATE}}
**Lead Recruiter / Operator:**
**Classification:** Internal / Commercial Recruitment
**Last Updated:** {{CREATED}}

---

## 1. Legal & Ethical Boundaries

**Jurisdiction(s):**
- Primary:
- Secondary (if roles are remote):

**Rules of Engagement (ROE):**
- Only collect publicly available contact information.
- Do not impersonate anyone or misrepresent the recruitment purpose.
- Source contact details only from public profiles, corporate directories, and legitimate professional networks.
- All data collection must be proportionate to winning and fulfilling an assignment.
- Data minimization: collect only what is needed to contact a hiring manager or candidate.

**Prohibited Actions:**
- Accessing non-public systems or accounts.
- Pretexting or social engineering.
- Scraping platforms in violation of their ToS (use rate limits and public pages only).
- Storing plaintext passwords or breach credentials.
- Retaining PII longer than required for the assignment pipeline.

**Data Retention & Destruction:**
- Raw discovery outputs: retained until assignment is won/lost, then reviewed.
- Contact records: kept in the local CRM (`recruit.db`, gitignored) only.
- PII and credentials must be purged from working directories before case close.

**Ethics Statement:**
This work follows legality, necessity, proportionality, minimization, and accountability.

---

## 2. Targets (In Scope)

### Target Sector / Role Type
-

### Target Companies
| Company | Domain | Role Advertised | Source URL | Priority |
|---------|--------|-----------------|------------|----------|
| | | | | |

### Hiring Managers / Contacts
| ID | Name | Role | Company | Evidence Source | Confidence |
|----|------|------|---------|-----------------|------------|
| | | | | | |

### Job Boards / Sources
- LinkedIn Jobs
- Seek / Indeed / Sector-specific boards
- Company careers pages

---

## 3. Out of Scope

- Any company or individual outside the target sector/role.
- Collecting data on candidates at this stage (that belongs in a candidate-search case).
- Automation that sends real outreach without explicit human approval.
- Posting ads or applying for roles on behalf of anyone.

---

## 4. Success / Exit Criteria

- [ ] At least one advertised role captured with company + role.
- [ ] Hiring manager identified or top candidates ranked with reasoning.
- [ ] Email/phone contact discovered with confidence and source.
- [ ] Outreach drafted and queued (status=draft).
- [ ] All findings logged in `entities/entity-model.md` and `logs/compound-run-log.md`.
- [ ] `verify-phase` passes.

---

## 5. Phase Plan

| Phase | Goal | Primary Tools | Exit Artifact |
|-------|------|---------------|---------------|
| SCAN | Capture advertised roles | job boards, LinkedIn, SERP | `artifacts/assignment-brief.md` |
| IDENTIFY | Find hiring manager | LinkedIn, company About, news | updated entity model |
| DISCOVER | Find contact details | `recruit discover`, OSINT providers | CRM contact rows |
| DRAFT | Write outreach | `recruit draft` | `outreach_log` rows |
| QUEUE | Hand off for send approval | CRM list/export | queued drafts |

---

## 6. Change Log

| Date | Change | Authorized By | Rationale |
|------|--------|---------------|-----------|
| {{CASE_DATE}} | Initial scope from assignment-hunt template | (self) | Bootstrap |

---

## 7. Sign-off

**Scope Approved By:** ___________________________ Date: ___________

**Operator Acknowledgment:** I have read and will adhere to this scope.
Signature: ___________________________ Date: ___________