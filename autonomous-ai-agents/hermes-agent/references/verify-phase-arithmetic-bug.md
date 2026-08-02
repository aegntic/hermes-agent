# verify-phase Bash Arithmetic Bug Fix

## The Bug

In `toolkit/bin/verify-phase`, the arithmetic increment pattern `((ERRORS++))` and `((WARNINGS++))` caused early script exit under `set -e` when the variable was initially 0.

```bash
# Problem: under set -e, ((VAR++)) returns exit code 1 when VAR is 0
ERRORS=0
((ERRORS++))        # Returns 1 (false), script exits!
echo "ERRORS=$ERRORS"  # Never reached
```

## Root Cause

Bash arithmetic evaluation `(( EXPRESSION ))` returns exit code 1 (false) when the expression evaluates to 0. Under `set -e`, any command returning non-zero exits the script immediately.

- `((ERRORS++))` returns 1 when ERRORS was 0
- `((WARNINGS++))` returns 1 when WARNINGS was 0

## The Fix

Use explicit assignment instead:

```bash
# Fixed: explicit assignment always returns 0
ERRORS=$((ERRORS + 1))
WARNINGS=$((WARNINGS + 1))
```

## Files Patched

- `toolkit/bin/verify-phase` — all occurrences of `((ERRORS++))` and `((WARNINGS++))` replaced

## Verification

After fix, `verify-phase --strict` works correctly:
- No early exit on warning counts
- Error/warning counts increment properly
- Exit code reflects actual pass/fail state

## General Lesson

Under `set -e`, avoid:
- `((VAR++))` / `((VAR--))` — use `VAR=$((VAR + 1))`
- `((VAR--))` — use `VAR=$((VAR - 1))`
- Any arithmetic that might evaluate to 0

This applies to all bash scripts in the toolkit and recruit-engine that use `set -euo pipefail`.