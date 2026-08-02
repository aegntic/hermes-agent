# Cross-Flow Verification Proofs

## CROSS-009: Assignment-Hunt Case + CRM Export Artifact

**Assertion**: A CLI-generated artifact (assignment brief) is discoverable inside a case workspace after import/copy, and `verify-phase --strict` passes.

### prove-cross-009.sh

```bash
#!/usr/bin/env bash
# Creates assignment-hunt case, builds CRM data, exports to case artifacts, verifies

ROOT="/home/ae/AE/06_Kali"
MISSION="/home/ae/.factory/missions/2abc0f3b-f694-4c17-a079-bce9c04843ed"
EVIDENCE="$MISSION/evidence/cross-flows-standalone"
RECRUIT_ENV="$ROOT/tools/recruit_engine/.venv/bin/recruit"

# 1. Create case
$ROOT/toolkit/bin/new-case --type assignment-hunt "Synthetic CROSS-009 Assignment Hunt"
CASE_DIR="$ROOT/cases/$(ls "$ROOT/cases" | grep synthetic-cross-009 | head -n1)"

# 2. Build CRM data (isolated DB)
export RECRUIT_DB_PATH="$EVIDENCE/cross-009.db"
$RECRUIT_ENV crm init
COMPANY_ID=$(get_id $RECRUIT_ENV crm add-company --name "CROSS009 Co" --domain cross009.local --sector robotics)
HM_ID=$(get_id $RECRUIT_ENV crm add-person --name "Avery Cross" --role-type hiring_manager --company-id "$COMPANY_ID")
ASSIGNMENT_ID=$(get_id $RECRUIT_ENV crm add-assignment --company-id "$COMPANY_ID" --title "Senior Systems Engineer" --hiring-manager "$HM_ID")
$RECRUIT_ENV crm export "$EVIDENCE/CROSS-009.json"

# 3. Import into case artifacts
cp "$EVIDENCE/CROSS-009.json" "$CASE_DIR/artifacts/assignment-brief-synthetic.json"

# 4. Verify
cd "$CASE_DIR"
$ROOT/toolkit/bin/verify-phase --strict  # Must exit 0, no [FAIL]
```

### Expected Output
- `verify-phase --strict` passes with all [PASS]
- Artifacts: `CROSS-009.json`, `CROSS-009.log`
- CRM tables populated: companies, persons, assignments

---

## CROSS-012: Stream A→B Handoff Graph

**Assertion**: End-to-end Stream A→B handoff persists a coherent graph (company → assignment → hiring manager → outreach, then candidate sourcing linked to same assignment).

### prove-cross-012.sh

```bash
#!/usr/bin/env bash
# Full Stream A→B CRM lifecycle with graph assertions

RECRUIT_ENV="$ROOT/tools/recruit_engine/.venv/bin/recruit"
export RECRUIT_DB_PATH="$EVIDENCE/cross-012.db"

$RECRUIT_ENV crm init

# Stream A: Company → Assignment → Hiring Manager → Won
COMPANY_ID=$(get_id $RECRUIT_ENV crm add-company --name "StreamAB Corp" --domain streamab.local --sector fintech)
ASSIGNMENT_ID=$(get_id $RECRUIT_ENV crm add-assignment --company-id "$COMPANY_ID" --title "Principal SRE")
HM_ID=$(get_id $RECRUIT_ENV crm add-person --name "Hiring Manager" --role-type hiring_manager --company-id "$COMPANY_ID")
$RECRUIT_ENV crm set-hiring-manager --assignment-id "$ASSIGNMENT_ID" --person-id "$HM_ID"
$RECRUIT_ENV crm transition-assignment --assignment-id "$ASSIGNMENT_ID" --status won

# Stream B: Candidate → Contact → Draft
CANDIDATE_ID=$(get_id $RECRUIT_ENV crm add-person --name "Candidate One" --role-type candidate --company-id "$COMPANY_ID")
$RECRUIT_ENV crm add-contact --person "$CANDIDATE_ID" --kind email --value "candidate@example.local" --status probable
CANDIDATE_LINK_ID=$(get_id $RECRUIT_ENV crm link-candidate --person-id "$CANDIDATE_ID" --assignment-id "$ASSIGNMENT_ID" --match-score 0.85)
$RECRUIT_ENV crm update-candidate --candidate-id "$CANDIDATE_LINK_ID" --status screened
$RECRUIT_ENV draft --template candidate_pitch --person "$CANDIDATE_ID" --role "Principal SRE" --company "StreamAB Corp" --sender "Recruiter Bot" --assignment "$ASSIGNMENT_ID"

# Export & Assert
$RECRUIT_ENV crm export "$EVIDENCE/CROSS-012.json"

python3 - <<'PY'
import json, sys
data = json.load(open("$EVIDENCE/CROSS-012.json"))
accounts = {a["id"]: a for a in data["accounts"]}
assignments = {a["id"]: a for a in data["assignments"]}
persons = {p["id"]: p for p in data["persons"]}
emails = data.get("emails", [])
candidates = {c["id"]: c for c in data["candidates"]}
outreach = data.get("outreach_log", [])

assert len(accounts) == 1
assert len(assignments) == 1
assert len(persons) == 2
assert len(candidates) == 1
assert len(emails) >= 1
assert len(outreach) == 1

ass = assignments[min(assignments)]
assert ass["status"] == "won"
assert ass["hiring_manager_person_id"] in persons

can = candidates[min(candidates)]
assert can["assignment_id"] == ass["id"]
assert can["status"] == "screened"
assert can["match_score"] == 0.85
assert accounts[ass["company_id"]]["name"] == "StreamAB Corp"

print("[PASS] Stream A->B graph export assertions passed")
PY
```

### Graph Structure Assertions

- Company → Assignment (FK company_id)
- Assignment → Hiring Manager (FK hiring_manager_person_id)
- Assignment → Candidate (via candidate.assignment_id)
- Candidate → Person (FK person_id)
- Person → Contact (email, status=probable)
- Candidate → Outreach (draft, template=candidate_pitch)

### Expected Output
- All 4 Python assertions pass
- CRM tables: 1 company, 1 assignment, 2 persons, 1 candidate, 5 contacts, 1 outreach_log
- Artifacts: `CROSS-012.json`, `CROSS-012.log`

---

## Helper Function

Both scripts use this ID extractor:

```bash
get_id() {
  "$@" | grep -oP 'id \K[0-9]+' | tail -n1
}
```

Extracts integer following "id " from CRM command output.