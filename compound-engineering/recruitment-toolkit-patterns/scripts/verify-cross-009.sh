#!/usr/bin/env bash
#
# prove-cross-009.sh
#
# VAL-CROSS-009: A CLI-generated artifact (assignment brief) is discoverable
# inside a case workspace after import/copy.
#
# This script creates an assignment-hunt case, uses the recruit CLI to build a
# tiny synthetic assignment, copies/export that artifact into the case workspace,
# then runs verify-phase and asserts no [FAIL].
#
# It does NOT send real email or post real job ads.
#
set -euo pipefail

ROOT="/home/ae/AE/06_Kali"
MISSION="/home/ae/.factory/missions/2abc0f3b-f694-4c17-a079-bce9c04843ed"
EVIDENCE="$MISSION/evidence/cross-flows-standalone"
RECRUIT_ENV="$ROOT/tools/recruit_engine/.venv/bin/recruit"
CASE_TITLE="Synthetic CROSS-009 Assignment Hunt"
CASE_SLUG="synthetic-cross-009-assignment-hunt"

get_id() {
  "$@" | grep -oP 'id \K[0-9]+' | tail -n1
}

cleanup() { rm -rf "$ROOT/cases/"*"$CASE_SLUG"; }

mkdir -p "$EVIDENCE"
rm -f "$EVIDENCE/CROSS-009.json" "$EVIDENCE/CROSS-009.log"
exec > >(tee "$EVIDENCE/CROSS-009.log") 2>&1

echo "=== CROSS-009 Proof Start: $(date -Iseconds) ==="

DB="$EVIDENCE/cross-009.db"
rm -f "$DB"

cleanup

if ! "$ROOT/toolkit/bin/new-case" --type assignment-hunt "$CASE_TITLE"; then
  echo "[FAIL] new-case --type assignment-hunt did not exit 0"
  exit 1
fi

CASE_DIR="$ROOT/cases/$(ls "$ROOT/cases" | grep "$CASE_SLUG" | head -n1)"
echo "[INFO] Case directory: $CASE_DIR"

export RECRUIT_DB_PATH="$DB"
$RECRUIT_ENV crm init
COMPANY_ID=$(get_id $RECRUIT_ENV crm add-company --name "CROSS009 Co" --domain cross009.local --sector robotics)
HM_ID=$(get_id $RECRUIT_ENV crm add-person --name "Avery Cross" --role-type hiring_manager --company-id "$COMPANY_ID" --headline "Head of Engineering" --confidence 0.5 --sources synthetic)
ASSIGNMENT_ID=$(get_id $RECRUIT_ENV crm add-assignment --company-id "$COMPANY_ID" --title "Senior Systems Engineer" --hiring-manager "$HM_ID" --notes "Synthetic assignment for CROSS-009")
$RECRUIT_ENV crm export "$EVIDENCE/CROSS-009.json"

ls -lh "$EVIDENCE/CROSS-009.json"

cp "$EVIDENCE/CROSS-009.json" "$CASE_DIR/artifacts/assignment-brief-synthetic.json"
cat > "$CASE_DIR/artifacts/cross-009-summary.md" <<EOF
# CROSS-009 Summary

- Company: CROSS009 Co (id=$COMPANY_ID)
- Hiring Manager: Avery Cross (id=$HM_ID)
- Assignment: Senior Systems Engineer (id=$ASSIGNMENT_ID)

Artifacts imported from CRM export.
EOF

if ! cd "$CASE_DIR"; then
  echo "[FAIL] cannot cd into case directory"
  cleanup
  exit 1
fi

if ! "$ROOT/toolkit/bin/verify-phase" --strict > "verification/cross-009-verify.log" 2>&1; then
  echo "[FAIL] verify-phase --strict failed"
  cat "verification/cross-009-verify.log"
  cleanup
  exit 1
fi

if grep -q '\[FAIL\]' "verification/cross-009-verify.log"; then
  echo "[FAIL] verify-phase log contains [FAIL] markers"
  cat "verification/cross-009-verify.log"
  cleanup
  exit 1
fi

echo "[PASS] verify-phase --strict passed with no [FAIL] markers"
echo
$RECRUIT_ENV crm list assignments
$RECRUIT_ENV crm list persons

cleanup

echo "=== CROSS-009 Proof Complete: $(date -Iseconds) ==="
echo "Evidence files: $EVIDENCE/CROSS-009.json $EVIDENCE/CROSS-009.log"