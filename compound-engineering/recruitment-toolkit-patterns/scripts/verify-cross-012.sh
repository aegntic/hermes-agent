#!/usr/bin/env bash
#
# prove-cross-012.sh
#
# VAL-CROSS-012: An end-to-end Stream A->Stream B graph is retained in the CRM.
#
# Flow exercised:
#   company -> assignment -> hiring manager
#                    \
#                     -> candidate -> contact -> outreach draft
#
# This script runs the full recruit CRM lifecycle, exports the graph, and
# asserts that the export contains the connected relationships.
#
# Nothing is sent to real people.
#
set -euo pipefail

ROOT="/home/ae/AE/06_Kali"
MISSION="/home/ae/.factory/missions/2abc0f3b-f694-4c17-a079-bce9c04843ed"
EVIDENCE="$MISSION/evidence/cross-flows-standalone"
RECRUIT_ENV="$ROOT/tools/recruit_engine/.venv/bin/recruit"

get_id() {
  "$@" | grep -oP 'id \K[0-9]+' | tail -n1
}

cleanup() { :; }

mkdir -p "$EVIDENCE"
rm -f "$EVIDENCE/CROSS-012.json" "$EVIDENCE/CROSS-012.log"
exec > >(tee "$EVIDENCE/CROSS-012.log") 2>&1

echo "=== CROSS-012 Proof Start: $(date -Iseconds) ==="

DB="$EVIDENCE/cross-012.db"
rm -f "$DB"
export RECRUIT_DB_PATH="$DB"

$RECRUIT_ENV crm init

COMPANY_ID=$(get_id $RECRUIT_ENV crm add-company --name "StreamAB Corp" --domain streamab.local --sector fintech)
echo "[INFO] company_id=$COMPANY_ID"

ASSIGNMENT_ID=$(get_id $RECRUIT_ENV crm add-assignment --company-id "$COMPANY_ID" --title "Principal SRE" --status prospect)
echo "[INFO] assignment_id=$ASSIGNMENT_ID"

HM_ID=$(get_id $RECRUIT_ENV crm add-person --name "Hiring Manager" --role-type hiring_manager --company-id "$COMPANY_ID" --current-role "VP Engineering" --confidence 0.6 --sources synthetic)
echo "[INFO] hiring_manager_id=$HM_ID"

$RECRUIT_ENV crm set-hiring-manager --assignment-id "$ASSIGNMENT_ID" --person-id "$HM_ID"

$RECRUIT_ENV crm transition-assignment --assignment-id "$ASSIGNMENT_ID" --status won

CANDIDATE_ID=$(get_id $RECRUIT_ENV crm add-person --name "Candidate One" --role-type candidate --company-id "$COMPANY_ID" --current-role "Senior SRE" --confidence 0.5 --sources synthetic)
echo "[INFO] candidate_id=$CANDIDATE_ID"

$RECRUIT_ENV crm add-contact --person "$CANDIDATE_ID" --kind email --value "candidate@example.local" --status probable --confidence 0.5 --source test

CANDIDATE_LINK_ID=$(get_id $RECRUIT_ENV crm link-candidate --person-id "$CANDIDATE_ID" --assignment-id "$ASSIGNMENT_ID" --match-score 0.85 --screen-notes "Strong fit, synthetic")
echo "[INFO] candidate_link_id=$CANDIDATE_LINK_ID"

$RECRUIT_ENV crm update-candidate --candidate-id "$CANDIDATE_LINK_ID" --status screened

$RECRUIT_ENV draft --template candidate_pitch --person "$CANDIDATE_ID" --role "Principal SRE" --company "StreamAB Corp" --sender "Recruiter Bot" --assignment "$ASSIGNMENT_ID"

$RECRUIT_ENV crm export "$EVIDENCE/CROSS-012.json"

ls -lh "$EVIDENCE/CROSS-012.json"

python3 - "$EVIDENCE/CROSS-012.json" <<'PY'
import json, sys
path = sys.argv[1]
data = json.load(open(path))

accounts = {a["id"]: a for a in data["accounts"]}
assignments = {a["id"]: a for a in data["assignments"]}
persons = {p["id"]: p for p in data["persons"]}
emails = data.get("emails", [])
candidates = {ca["id"]: ca for ca in data["candidates"]}
outreach = data.get("outreach_log", [])

assert len(accounts) == 1, "expected one company/account"
assert len(assignments) == 1, "expected one assignment"
assert len(persons) == 2, "expected two persons"
assert len(candidates) == 1, "expected one candidate link"
assert len(emails) >= 1, "expected at least one email contact"
assert len(outreach) == 1, "expected one outreach draft"

ass = assignments[min(assignments)]
assert ass["status"] == "won", f"expected assignment won, got {ass['status']}"
assert ass["hiring_manager_person_id"] in persons, "assignment missing hiring manager"

can = candidates[min(candidates)]
assert can["assignment_id"] == ass["id"], "candidate not linked to assignment"
assert can["status"] == "screened"
assert can["match_score"] == 0.85

assert accounts[ass["company_id"]]["name"] == "StreamAB Corp"
print("[PASS] Stream A->B graph export assertions passed")
PY

$RECRUIT_ENV crm list companies
$RECRUIT_ENV crm list assignments
$RECRUIT_ENV crm list persons
$RECRUIT_ENV crm list candidates
$RECRUIT_ENV crm list contacts

echo "=== CROSS-012 Proof Complete: $(date -Iseconds) ==="
echo "Evidence files: $EVIDENCE/CROSS-012.json $EVIDENCE/CROSS-012.log"