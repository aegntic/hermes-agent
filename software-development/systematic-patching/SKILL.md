---
name: systematic-patching
description: Avoid blind patching - read full files, test changes, work systematically. Covers the workflow correction 'stop guessing and actually get this right'.
---

# Systematic Patching

## The Problem

Blindly patching parts of a file without reading the full context leads to:
- Removing important code the user just added
- Syntax errors from partial reads
- Multiple round-trips to fix the same issue
- User frustration: "you have removed important things just now"

## The Fix

### 1. Read the FULL file first

```bash
# Wrong - reading with offset/limit
read_file(path='file.tsx', offset=100, limit=50)

# Right - read the complete file
read_file(path='file.tsx')
```

### 2. Test before claiming success

After a patch, verify the fix works:

```bash
# For Next.js apps
cd project && npm run build  # or bun run build

# For API fixes, test the endpoint
curl -s "http://localhost:3000/api/endpoint" | head -c 500
```

### 3. Multiple related files? Fix them all in one pass

If a change affects multiple files (e.g., removing simulation mode), find ALL references FIRST:

```bash
grep -r "simulationActive" src/ 2>/dev/null | grep -v "node_modules"
```

Then patch ALL files before claiming done.

## Workflow

1. **Read** full file(s) related to the issue
2. **Identify** all places needing changes
3. **Patch** systematically (all files, not just one)
4. **Test** to verify the fix works
5. **Claim** success only after verification

## Pitfalls

- **Partial file reads** → Missed context, broken patches
- **Guessing** → Wrong fixes, wasted time
- **Single-file focus** → Other files still broken
- **Claiming success without testing** → User finds the bug
- **Accidental import removal** → When doing multiple patches to the same file, a later patch can undo an earlier one (e.g., removing an import that a previous patch added). After every patch, re-read the file's import section to verify nothing was lost. If `Error occurred prerendering page` with `ReferenceError: X is not defined` appears, an import was likely removed. Common pattern: patch A adds `import { ToastNotificationSystem }`, patch B rewrites the import block and accidentally drops it. **Fix**: After each patch, `read_file` the top 15 lines of the file to verify all expected imports are still present.
- **Port freeing** → `fuser -k 3000/tcp` is more reliable than `lsof -ti:3000 | xargs kill -9` for freeing ports. The `next-server` child process often survives the parent kill.
- **Implementation-only sweep for library/protocol swaps** → When a request says things like "use X everywhere", "swap Y for Z", or "clean up the kinks", change the implementation first, then sweep the adjacent frontend presets/static registries/README/docs. These usually lag one-to-one and leave hidden runtime mismatches. If you updated a backend registry or npx-builtin path, grep/rg the repo for the old package name; if it still appears in UI constants or README blocks, patch those too before claiming done.
- **Rerunning a broken command unchanged** → If a health check or restart already failed once, do not repeat it unchanged. Treat the initial failure as state to investigate (running services, missing deps, lock/port conflicts) and verify the actual state first: one restart loop is not debugging.

## User Signal

When user says:
- "stop guessing and actually get this right"
- "you have removed important things just now"
- "not just markets.. analyze the top performing wallets"

→ You're patching blindly. Stop, read the full file, work systematically.