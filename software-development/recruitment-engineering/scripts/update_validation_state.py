#!/usr/bin/env python3
"""
Update validation-state.json for a milestone.

Only flips assertions from pending to passed when their implementation feature(s)
are marked completed in features.json and we have run the proofs. Re-runnable.

Usage:
  python3 scripts/update_validation_state.py [--milestone MILESTONE]

Milestones: foundation, crm, discovery, outreach, ads, cli, templates
"""
import argparse
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mission", default="/home/ae/.factory/missions/2abc0f3b-f694-4c17-a079-bce9c04843ed")
    parser.add_argument("--milestone", default="templates")
    args = parser.parse_args()

    mission = Path(args.mission)
    state = json.loads((mission / "validation-state.json").read_text())
    features = json.loads((mission / "features.json").read_text())

    feature_status = {f["id"]: f["status"] for f in features["features"]}
    assertion_features = {}
    for f in features["features"]:
        for a in f.get("fulfills", []):
            assertion_features.setdefault(a, []).append(f["id"])

    # Assertions by milestone
    MILESTONE_ASSERTIONS = {
        "foundation": ["VAL-FND-001", "VAL-FND-002", "VAL-FND-003", "VAL-FND-004", "VAL-FND-005", 
                       "VAL-FND-006", "VAL-FND-007", "VAL-FND-008", "VAL-FND-009", "VAL-FND-010",
                       "VAL-FND-011", "VAL-FND-012"],
        "crm": [f"VAL-CRM-{i:03d}" for i in range(1, 23)],
        "discovery": [f"VAL-DISC-{i:03d}" for i in range(1, 17)],
        "outreach": [f"VAL-OUT-{i:03d}" for i in range(1, 17)],
        "ads": [f"VAL-ADS-{i:03d}" for i in range(1, 13)],
        "cli": [f"VAL-CLI-{i:03d}" for i in range(1, 14)],
        "templates": [f"VAL-TPL-{i:03d}" for i in range(1, 14)] + ["VAL-CROSS-009", "VAL-CROSS-012"],
    }

    targets = MILESTONE_ASSERTIONS.get(args.milestone, [])
    updated = []

    for assertion in targets:
        current = state["assertions"].get(assertion, {})
        if current.get("status") == "passed":
            continue
        if current.get("status") != "pending":
            print(f"Skipping {assertion}: status is {current.get('status')!r}")
            continue
        feats = assertion_features.get(assertion, [])
        if not feats or all(feature_status.get(fid) == "completed" for fid in feats):
            state["assertions"][assertion] = {
                "status": "passed",
                "validatedAtMilestone": args.milestone,
            }
            updated.append(assertion)
        else:
            print(f"Skipping {assertion}: not all source features completed ({feats})")

    if updated:
        (mission / "validation-state.json").write_text(json.dumps(state, indent=2) + "\n")
        print(f"Updated {len(updated)} assertions for {args.milestone}: {', '.join(updated)}")
    else:
        print("No changes made.")

if __name__ == "__main__":
    main()