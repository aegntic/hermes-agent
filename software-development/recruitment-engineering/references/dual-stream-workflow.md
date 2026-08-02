# Dual-Stream Recruitment Workflow

## Stream A: Assignment Hunting (Revenue Engine)

**Goal**: Find companies advertising roles, identify hiring managers, discover contacts, win assignments.

### Phases
| Phase | Goal | Primary Tools | Exit Artifact |
|-------|------|---------------|---------------|
| SCAN | Capture advertised roles | Job boards, LinkedIn, SERP | `artifacts/assignment-brief.md` |
| IDENTIFY | Find hiring manager | LinkedIn, company About, news | Updated entity-model |
| DISCOVER | Find contact details | `recruit discover`, OSINT providers | CRM contact rows |
| DRAFT | Write outreach | `recruit draft` | `outreach_log` rows (status=draft) |
| QUEUE | Hand off for send approval | CRM list/export | Queued drafts |
| CLOSE | Pipeline metrics + retention | CRM export | Final metrics |

### Key Principles
- Speed wins: every hour between winning assignment and pitching candidates is competitor time
- Only scan public job boards — this is research, not outreach
- Hiring manager identity: search company for who runs the team/department (LinkedIn titles, org charts, news mentions)
- Contact discovery: email pattern inference + MX validation + public profiles
- All drafts queued for human review — never auto-send

## Stream B: Candidate Sourcing (Fulfillment Engine)

**Goal**: From position description + client brief, find qualified candidates, get them interested, deliver resumes fast.

### Phases
| Phase | Goal | Primary Tools | Exit Artifact |
|-------|------|---------------|---------------|
| INIT | Scope + position brief | — | `artifacts/position-brief.md` |
| AD | Write job ad | `recruit ad write` | `artifacts/job-ad.md` |
| SOURCE | Find candidates | LinkedIn, GitHub, sector communities | Updated entity-model |
| DISCOVER | Find contact details | `recruit discover` | CRM contacts |
| SCREEN | Rate against role | Position brief | Screen notes |
| PITCH | Draft outreach | `recruit draft` | `outreach_log` rows |
| DELIVER | Hand to client | CRM export | `artifacts/candidate-pack.json` |
| CLOSE | Pipeline metrics | — | Final metrics |

### Key Principles
- Post ad immediately — don't sit on it
- Best candidates are employed — pitch matters
- Screen aggressively — filter out time-wasters
- First to put good candidates in front of hiring manager usually wins
- Coordinate interviews ASAP — remove friction

## Shared Infrastructure

### OSINT Engines (person-finding)
- **nexfil**: Username enumeration across platforms
- **social-analyzer**: Profile analysis + contact inference
- **sn0int**: Semi-automated OSINT framework
- **LeakSearch**: Credential/leak correlation
- **bbot**: Passive reconnaissance
- **theHarvester**: Email/subdomain enumeration

### CRM as System of Record
All entities, contacts, assignments, candidates, outreach, and audit events live in `recruit.db` (SQLModel + SQLite).

### Contact Discovery Pipeline (Gold Mine)
1. Name + company/domain → corporate email pattern inference
2. MX validation (cached per domain)
3. Confirmation via public profiles / professional directories
4. Phone lookup where publicly listed
5. Confidence scoring (0.0–1.0) + source trail
6. Store in CRM with status: `verified` | `probable` | `unverified`

## Human Gates (Never Auto-Send)

| Action | Gate |
|--------|------|
| Send outreach to hiring manager | Human approval (`recruit send --confirm`) |
| Post job ad to live board | Human approval (`recruit ad post --dry-run` then manual) |
| Send candidate pitch | Human approval |
| Submit candidate to client | Human approval |

## Case Lifecycle Verification

Every phase must produce:
1. Entry criteria documented in `compound-run-log.md`
2. Work + tool invocations logged with timestamps
3. Raw outputs saved to `raw/<tool>/`
4. Entity model updated
5. At least one durable artifact (`artifacts/`, `reports/`, `graph/`)
6. Full verification checklist worked through
7. Sign-off in log

`verify-phase --strict` enforces: non-empty entity-model + artifact exists.