# Factory Mission Integration Pattern

When a Factory mission is active at `~/.factory/missions/<id>/`, treat it as the orchestration layer. The mission directory contains:

**Key Files:**
- `mission.md` — Mission spec and constraints
- `AGENTS.md` — Mission-specific AGENTS.md (overrides workspace AGENTS.md)
- `validation-contract.md` — Assertion definitions (VAL-*, CROSS-*)
- `features.json` — Feature tree with preconditions, expected behaviors, fulfills mapping
- `validation-state.json` — Per-assertion status (pending/passed/blocked)
- `handoffs/` — Inter-agent handoff transcripts
- `evidence/` — Proof artifacts (scripts, JSON outputs, logs)
- `progress_log.jsonl` — Event stream

**Working with Missions:**
1. **Read first**: `mission.md`, `validation-contract.md`, `features.json`, `validation-state.json`
2. **Identify pending assertions** from `validation-state.json` (filter `status: "pending"`)
3. **Map assertions to features** via `features.json` fulfills field
4. **Execute work** in the workspace repo (e.g., `/home/ae/AE/06_Kali/tools/recruit_engine/`)
5. **Produce evidence** in `evidence/` (scripts, JSON, logs)
6. **Update state** via deterministic script (see `update_validation_state.py`)
7. **Mark features completed** in `features.json`

**Cross-Flow Evidence Pattern:**
Create standalone shell scripts in `evidence/cross-flows-standalone/` that:
- Create cases via `new-case --type assignment-hunt|candidate-search`
- Use `recruit crm` CLI to build CRM graphs
- Import/export artifacts into case workspaces
- Run `verify-phase --strict`
- Output JSON evidence + logs for `validation-state.json` update

**Agent-Native CLI Pattern (recruit-agent):**
```bash
# JSON in, JSON out, exit 0/non-zero
recruit-agent pipeline status
recruit-agent case create --type assignment-hunt --title "Fintech Sales"
recruit-agent crm company add --name "Acme" --domain acme.com --sector fintech
recruit-agent discover --name "Jane" --company "Acme" --domain acme.com
recruit-agent draft --template hiring_manager_pitch --person-id 1 --role "Sr Dev" --company "Acme" --sender "Me"
recruit-agent send --outreach-id 1 --confirm true
recruit-agent ad write --pd-stdin -   # PD text via stdin
```

**Environment Variables for Non-Interactive Contexts:**
```bash
export SMTP_USER="gmail@gmail.com"
export SMTP_PASS="xxxx xxxx xxxx xxxx"
recruit-agent init
```

**Validation State Update Script Pattern:**
```python
# Read validation-state.json, features.json
# For each pending assertion:
#   if all fulfilling features have status "completed":
#       mark assertion as passed with validatedAtMilestone
# Safe to re-run, only flips pending -> passed
```

**Key Constraints:**
- Never auto-send real email or post real job ads (human gate required)
- Never modify embedded tool repos (LeakSearch/, nexfil/, social-analyzer/, etc.)
- Keep all PII/credentials gitignored
- All evidence scripts must work offline and not depend on external services