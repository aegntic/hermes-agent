# verify-phase Arithmetic Bug Fix

## The Bug

In `toolkit/bin/verify-phase`, the `set -e` shell option combined with bash arithmetic `((VAR++))` caused early script exit when warnings fired.

### Problematic Code

```bash
check() {
  local desc="$1"
  local cmd="$2"
  if eval "$cmd" >/dev/null 2>&1; then
    pass "$desc"
  else
    fail "$desc"
    ((ERRORS++))   # <-- returns 0 when ERRORS was 0, triggers set -e
  fi
}

warn_check() {
  # same pattern with ((WARNINGS++))
}
```

When `ERRORS` or `WARNINGS` was 0, the post-increment `((VAR++))` evaluates to 0 (false), causing `set -e` to exit the script immediately — before other checks could run.

## The Fix

Replace `((VAR++))` with explicit assignment:

```bash
check() {
  local desc="$1"
  local cmd="$2"
  if eval "$cmd" >/dev/null 2>&1; then
    pass "$desc"
  else
    fail "$desc"
    ERRORS=$((ERRORS + 1))   # <-- always evaluates to new value (non-zero)
  fi
}

warn_check() {
  local desc="$1"
  local cmd="$2"
  if eval "$cmd" >/dev/null 2>&1; then
    pass "$desc"
  else
    warn "$desc"
    WARNINGS=$((WARNINGS + 1))
  fi
}
```

## Why This Works

- `ERRORS=$((ERRORS + 1))` always evaluates to the new value (1, 2, 3...) which is non-zero (true)
- No early exit from `set -e`
- All checks run to completion
- Summary correctly reports all errors and warnings

## Verification

After fix:
- `verify-phase` runs all checks even with warnings
- `verify-phase --strict` correctly fails on warnings (treats warnings as errors in summary)
- Exit code 0 only when no errors (and no warnings in strict mode)