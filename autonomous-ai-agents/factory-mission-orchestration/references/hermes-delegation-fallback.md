# Hermes Delegation Fallback — When Subagent Swarms Fail

## Signal

A `delegate_task` call fails with a provider-level spending/credit error such as:

```
Error code: 403 - {'code': 'personal-team-blocked:spending-limit', ...}
```

This is a provider wallet issue, not a code issue. Do not keep retrying the same subagent provider.

## Immediate fallback

1. **Announce the block** in one line, then keep moving. The user cares about the mission outcome, not retry rituals.
2. **Pivot to direct execution** inside the current session. Split the work into parallel, isolated workstreams manually:
   - Workstream A: code / templates
   - Workstream B: docs / mission map
   - Workstream C: cross-flow proof scripts
   - Workstream D: validation-state integration
3. Run each workstream to completion using `terminal`, `execute_code`, and file tools.
4. Synthesize results and update state.

## Mandatory check before implementing

Always inspect `git log --oneline` and `git diff --stat` before writing new code in a mission workspace. If the commits already cover the requested change, the value-add is **verification + state closure**, not re-implementation.

```bash
git log --oneline -20
git diff --stat
git diff HEAD -- path/to/suspected/files
```

Redundant re-implementation wastes tokens and creates confusion.

## Proof-script hygiene

When creating standalone evidence scripts for Factory validation:

- Use isolated state files (e.g., `RECRUIT_DB_PATH=/tmp/...`) so re-runs are clean.
- Capture human-readable output and structured JSON artifacts in `evidence/`.
- Never send real email or submit real ads in a proof script.
- Parse CLI IDs from output with regex rather than brittle `tail -n1`.
- Verify assertions with a small Python snippet, not just eyeballing tables.

## Bash pitfall: `set -e` + arithmetic increment

A common pre-existing bug in shell verifiers is using standalone `((ERRORS++))` or `((WARNINGS++))` under `set -e`. When the variable is `0`, the arithmetic command returns exit status `1` and the script dies silently.

Fix:

```bash
ERRORS=$((ERRORS + 1))
WARNINGS=$((WARNINGS + 1))
```

## When to escalate

If the fallback requires a decision on the hard-line list in `AGENTS.md` (send real email, post real ad, spend money, expose credentials), stop and ask the user.
