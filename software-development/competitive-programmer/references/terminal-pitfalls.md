# Terminal Tool Pitfalls (Hermes Agent)

Discovered 2026-05-02 during polymarket-auto production conversion.

## CRASH: `ps aux | grep | awk | xargs kill`

Using `ps aux | grep "next" | awk '{print $2}' | xargs kill -9` triggers `signal 1` (SIGHUP) and crashes the entire system.

**Why:** The `ps aux` + `grep` + `awk` + `xargs` pipeline is too aggressive for the Hermes terminal tool. It sends SIGHUP to the entire process group.

**Fix:** Use targeted PIDs or simpler commands:
```bash
# BAD (crashes system):
ps aux | grep "next" | awk '{print $2}' | xargs kill -9

# GOOD:
pkill -f "next dev"
kill -9 <PID>
lsof -ti :3000 2>/dev/null | xargs -r kill -9
```

---

## REJECT: Long-lived server processes

Terminal tool rejects foreground commands that start watch/serve processes with:
```
This foreground command appears to start a long-lived server/watch process. Run it with background=true, verify readiness (health endpoint/log signal), then execute tests in a separate command.
```

**Fix:** Always use `background=true` for dev servers:
```bash
# BAD:
cd ~/project && bun run dev

# GOOD:
terminal(background=true, command="cd ~/project && bun run dev > /tmp/dev.log 2>&1")
# Then check with:
process(action='poll', session_id="proc_xxx")
process(action='log', session_id="proc_xxx")
```

---

## CRASH: `bash -c '...'` wrappers

Running commands inside `bash -c '...'` wrappers often causes `signal 1` crashes.

**Fix:** Run commands directly without wrapper:
```bash
# BAD:
bash -c 'cd ~/project && bun run dev'

# GOOD:
cd ~/project && bun run dev
```

---

## SYNTAX: `curl` redirects

The syntax `curl ... <http://url> 2>&1` is broken (bash redirect inside curl argument).

**Fix:**
```bash
# BAD:
curl -s -o /dev/null -w "%{http_code}" <http://localhost:3000> 2>&1

# GOOD:
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000
```

---

## PORT CONFLICTS: ESTABLISHED connections

`lsof -i :PORT` may show ESTABLISHED connections from browsers even after server is killed.

**Fix:** Kill the server PID directly, then wait for browser connections to timeout:
```bash
# Kill server by name (safer than by port):
pkill -f "next dev"
sleep 2
lsof -i :3000  # Should be empty
```

---

## Next.js useQuery undefined data

`data ?? []` fails if `data` from `useQuery` is not iterable (initially `undefined`).

**Example error:**
```
Uncaught TypeError: (apiTrades ?? []) is not iterable
    at TradeFeed.useMemo[allTrades] (TradeFeed.tsx:65:34)
```

**Fix:** Always guard with `Array.isArray()`:
```typescript
// BAD:
for (const t of apiTrades ?? []) { ... }

// GOOD:
for (const t of (Array.isArray(apiTrades) ? apiTrades : [])) { ... }

// OR initialize with empty array in useQuery:
const { data: apiTrades = [] } = useQuery<Trade[]>({
  queryKey: ['trades'],
  queryFn: () => fetch('/api/trades').then(r => r.json()),
})
```

---

## SUMMARY: Safe Terminal Patterns

| Task | Safe Pattern |
|------|---------------|
| Kill process on port | `lsof -ti :PORT 2>/dev/null | xargs -r kill -9` |
| Start dev server | `terminal(background=true, command="...")` |
| Check server ready | `process(action='poll', session_id=...)` |
| Test HTTP | `curl -s -o /dev/null -w "%{http_code}" URL` |
| Kill by name | `pkill -f "process-name"` |
| Guard useQuery | `Array.isArray(data) ? data : []` |
