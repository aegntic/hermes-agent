# Cross-Flow Validation Patterns

## CROSS-009: CLI Artifact Discoverable in Case Workspace

**Assertion**: A CLI-generated artifact (assignment brief) is discoverable inside a case workspace after import/copy.

### Proof Pattern
```bash
# 1. Create assignment-hunt case
toolkit/bin/new-case --type assignment-hunt "Synthetic Case"

# 2. Create synthetic assignment via CRM
export RECRUIT_DB_PATH=/tmp/cross-009.db
recruit crm init
COMPANY_ID=$(get_id recruit crm add-company --name "Test Co" --domain test.local --sector tech)
HM_ID=$(get_id recruit crm add-person --name "HM" --role-type hiring_manager --company-id $COMPANY_ID)
ASSIGNMENT_ID=$(get_id recruit crm add-assignment --company-id $COMPANY_ID --title "Role" --hiring-manager $HM_ID)

# 3. Export CRM and copy into case artifacts/
recruit crm export > /tmp/export.json
cp /tmp/export.json $CASE_DIR/artifacts/assignment-brief-synthetic.json

# 4. Verify case passes strict verification
cd $CASE_DIR && toolkit/bin/verify-phase --strict
```

### Key Requirements
- `verify-phase --strict` must pass (structure + OPSEC + artifact exists)
- Case created via `new-case --type assignment-hunt`
- CRM export placed in `artifacts/`

## CROSS-012: End-to-End Stream A→B Graph Coherence

**Assertion**: An end-to-end Stream A→B handoff persists a coherent graph.

### Graph Structure
```
company (Stream A target)
  └── assignment (role, status=won)
        ├── hiring_manager (person, role_type=hiring_manager)
        └── candidate (person, role_type=candidate)
              └── contact (email, status=probable)
                    └── outreach_log (status=sent/draft)
```

### Proof Pattern
```bash
# Isolated DB
export RECRUIT_DB_PATH=/tmp/cross-012.db
recruit crm init

# Stream A: company → assignment → hiring manager → won
COMPANY_ID=$(add_company "StreamAB Corp" streamab.local fintech)
ASSIGNMENT_ID=$(add_assignment $COMPANY_ID "Principal SRE")
HM_ID=$(add_person "Hiring Manager" hiring_manager $COMPANY_ID)
set_hiring_manager $ASSIGNMENT_ID $HM_ID
transition_assignment $ASSIGNMENT_ID won

# Stream B: candidate → contact → draft
CAND_ID=$(add_person "Candidate One" candidate $COMPANY_ID)
add_contact $CAND_ID email "candidate@example.local" probable
LINK_ID=$(link_candidate $CAND_ID $ASSIGNMENT_ID 0.85)
update_candidate $LINK_ID screened
draft --template candidate_pitch --person $CAND_ID --role "Principal SRE" --company "StreamAB Corp" --sender "Bot" --assignment $ASSIGNMENT_ID

# Export and assert
recruit crm export > /tmp/graph.json
python3 -c "
import json
d = json.load(open('/tmp/graph.json'))
assert len(d['accounts']) == 1
assert len(d['assignments']) == 1
assert len(d['persons']) == 2
assert len(d['candidates']) == 1
assert len(d['emails']) >= 1
assert len(d['outreach_log']) == 1
ass = d['assignments'][1]
assert ass['status'] == 'won'
assert ass['hiring_manager_person_id'] in d['persons']
can = d['candidates'][1]
assert can['assignment_id'] == ass['id']
assert can['status'] == 'screened'
assert can['match_score'] == 0.85
print('[PASS] Graph coherent')
"
```

### Evidence Collection
- `prove-cross-009.sh` + `CROSS-009.json` + `CROSS-009.log`
- `prove-cross-012.sh` + `CROSS-012.json` + `CROSS-012.log`

### Validation in CI
```bash
# Run both proofs
cd /home/ae/.factory/missions/<mission-id>/evidence/cross-flows-standalone
./prove-cross-009.sh
./prove-cross-012.sh
```

## Common Patterns

### Get ID Helper
```bash
get_id() {
  "$@" | grep -oP 'id \K[0-9]+' | tail -n1
}
```

### Cleanup Pattern
```bash
cleanup() { rm -rf "$ROOT/cases/"*synthetic*; }
trap cleanup EXIT
```

### Isolated DB
```bash
DB="/tmp/cross-xxx.db"
rm -f "$DB"
export RECRUIT_DB_PATH="$DB"
```