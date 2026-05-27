# StealthTrace Syntax Bug — 2026-05-10

## Issue
`stealthtrace.py` line 680 threw `SyntaxError: unterminated string literal (detected at line 680)` due to a nested f-string with inline `max()` + ternary expression wrapped in parentheses.

## Root Cause
```python
# BROKEN — nested parens inside f-string ambiguous to parser
lines.append(f"PRIMARY EDGE: LAYER 1 + LAYER {max(
    range(2, 6), key=lambda i: wallet[f'l{i}_score']
) if wallet['total_score'] > 0 else '3'}")
```

The `{max(... ) if ... else '3'}` expression inside the f-string confuses the parser when the expression itself contains parentheses from the `max()` call split across lines.

## Fix
Extract the ternary into a variable before the f-string:
```python
primary_layer = (
    max(range(2, 6), key=lambda i: wallet[f"l{i}_score"])
    if wallet["total_score"] > 0
    else "3"
)
lines.append(f"PRIMARY EDGE: LAYER 1 + LAYER {primary_layer}")
```

## Prevention
Avoid complex expressions (ternaries + function calls with parens) inside f-string `{}` blocks. Always extract to a variable when the expression spans multiple lines or contains nested parentheses.