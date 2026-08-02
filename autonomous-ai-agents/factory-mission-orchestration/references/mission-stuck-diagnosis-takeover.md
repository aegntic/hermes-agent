# Mission Stuck Diagnosis + Hermes Takeover

## Quick signals

| Signal | Meaning |
|--------|---------|
| `state.json` → `"state": "paused"` | Orchestrator not advancing features |
| `progress_log.jsonl` ends with `mission_paused` or tool cancelled by user | Human interrupt or UI cancel |
| `droid` PIDs high CPU, cwd = mission workingDirectory | UI/session still open; not proof of progress |
| Session jsonl last messages: `Tool execution cancelled by user` / `Request interrupted` | Stuck after cancel |
| Handoffs exist for features A,B,C but next READY not started | Resume at next READY, not from scratch |

## Locate active mission

```bash
ls -lt ~/.factory/missions/ | head
# newest UUID dir is usually current
cat ~/.factory/missions/<id>/state.json
tail -n 20 ~/.factory/missions/<id>/progress_log.jsonl
pgrep -af 'droid exec'
```

Sessions often live under:

```text
~/.factory/sessions/-home-ae-.../<mission-or-worker-uuid>.jsonl
```

Orchestrator session id frequently matches the mission directory name.

## Features graph

`features.json` entries have `id`, `preconditions`, `skillName`.

- DONE: appears as `worker_completed` success in progress_log (or known commit handoff)
- READY: all preconditions DONE, not yet completed
- BLOCKED: missing preconditions

Python sketch:

```python
done = {"m0-a", "m0-b"}  # from progress_log worker_completed featureIds
for f in features:
    ready = all(p in done for p in f["preconditions"])
```

## Takeover checklist

1. Confirm user wants Hermes to execute (not re-dispatch droid)
2. Identify next READY `featureId` + `skillName`
3. Read mission skill under `missions/<id>/skills/<skillName>/SKILL.md`
4. `git log` / `git status` on workingDirectory — skip already-landed work
5. Implement feature, run mission validators, keep uncommitted unless asked
6. Append progress_log:

```json
{"timestamp":"...Z","type":"hermes_takeover","featureId":"...","message":"...","status":"in_progress_local|done_local"}
```

7. Report: mission id, completed features, next READY remaining, test evidence

## Do not

- Wipe or recreate the mission dir to "fix" pause
- Ignore existing handoff commits and re-scaffold
- Mark Factory `state.json` completed without real validation
- Assume droid will auto-pick up Hermes file changes without resume/takeover

## Related worker pitfall (Kotlin tests)

Mission workers using JUnit 5 + coroutines: expression-body tests with `= runBlocking { asserts }` return AssertJ types → **JUnit skips them**. Always:

```kotlin
@Test
fun `name`() {
    runBlocking {
        // asserts
    }
}
```
