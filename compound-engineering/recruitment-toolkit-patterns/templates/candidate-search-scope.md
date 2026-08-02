# Candidate Search Scope Template

**Case:** {{CASE_SLUG}}
**Date Opened:** {{CASE_DATE}}
**Lead Recruiter / Operator:**
**Classification:** Internal / Commercial Recruitment
**Last Updated:** {{CREATED}}

---

## 1. Legal & Ethical Boundaries

**Jurisdiction(s):**
- Primary:
- Secondary (if candidates are remote):

**Rules of Engagement (ROE):**
- Only collect publicly available candidate data.
- Do not misrepresent the role or the client when sourcing.
- Source candidates from public profiles, professional networks, job boards, and sector communities.
- All data collection must be proportionate to filling the role.
- Data minimization: collect only what is needed to assess fit and make contact.

**Prohibited Actions:**
- Impersonating the client or candidate.
- Pretexting or social engineering.
- Scraping platforms in violation of their ToS.
- Storing plaintext passwords or breach credentials.
- Retaining candidate PII longer than required for the search.

**Data Retention & Destruction:**
- Candidate contact records: stored only in the local CRM (`recruit.db`, gitignored).
- Raw discovery outputs: reviewed at case close and purged unless needed.
- No candidate PII committed to version control.

**Ethics Statement:**
This work follows legality, necessity, proportionality, minimization, and accountability.

---

## 2. Targets (In Scope)

### Position

- **Role title:**
- **Client / Company:**
- **Location / remote policy:**
- **Salary band:**
- **Must-have skills:**
- **Nice-to-have skills:**

### Source Channels

- LinkedIn
- GitHub / sector communities
- Job boards (Indeed, Seek, sector-specific)
- Referrals (logged separately)

### Candidates

| ID | Name | Current Role | Company | Fit Score | Confidence | Source | Status |
|----|------|--------------|---------|-----------|------------|--------|--------|
| P001 | | | | | | | sourced |

**Status values:** `sourced` | `screened` | `pitched` | `interviewing` | `offered` | `rejected` | `withdrawn`

---

## 3. Out of Scope

- Collecting data on candidates not relevant to this role.
- Contacting candidates without an approved pitch.
- Sharing candidate data outside the client/recruiter loop.
- Any outbound send that bypasses the human gate in `recruit send`.

---

## 4. Success / Exit Criteria

- [ ] Position brief captured in `artifacts/position-brief.md`.
- [ ] Job ad written and queued for review/posting.
- [ ] At least one candidate sourced with contact details.
- [ ] Candidates screened against requirements.
- [ ] Outreach drafted and queued (status=draft).
- [ ] All sourcing logged in `entities/entity-model.md` and `logs/compound-run-log.md`.
- [ ] `verify-phase` passes.

---

## 5. Phase Plan

| Phase | Goal | Primary Tools | Exit Artifact |
|-------|------|---------------|---------------|
| INIT | scope + position brief | | `artifacts/position-brief.md` |
| AD | write job ad | `recruit ad write` | `artifacts/job-ad.md` |
| SOURCE | find candidates | LinkedIn, GitHub, SERP | updated entity model |
| DISCOVER | find contact details | `recruit discover` | CRM contacts |
| SCREEN | rate against role | position brief | screen notes |
| PITCH | draft outreach | `recruit draft` | outreach_log rows |
| DELIVER | hand resumes to client | CRM export | `artifacts/candidate-pack.json` |

---

## 6. Change Log

| Date | Change | Authorized By | Rationale |
|------|--------|---------------|-----------|
| {{CASE_DATE}} | Initial scope from candidate-search template | (self) | Bootstrap |

---

## 7. Sign-off

**Scope Approved By:** ___________________________ Date: ___________

**Operator Acknowledgment:** I have read and will adhere to this scope.
Signature: ___________________________ Date: ___________