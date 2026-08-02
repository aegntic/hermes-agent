---
name: factory-mission-orchestration
description: "How to properly dispatch, monitor, complete, diagnose stuck, and take over Factory droid missions."
version: 1.2.0
---

# Factory Mission Orchestration

## Core Principle
For any non-trivial, multi-step autonomous task, **do not attempt to execute it directly in the current session** unless the user explicitly asks Hermes to **take over**, **unstick**, or **finish** a mission. Default path: dispatch through Factory droid with full context. Takeover path: stuck diagnosis + next READY feature.

## When to Use
- Complex feature development or skill creation
- Tasks requiring multiple workers or validation steps
- Work that benefits from parallel execution and structured oversight
- Any task where the user has previously indicated "use missions" or "dispatch via droid"
- User says mission/droid is stuck, paused, spinning, or "take over the mission"
- User wants remaining mission features finished via swarms / e2e / compound engineering

## Workflow
1. Create a mission directory under `~/.factory/missions/<name>/`
2. Write a clear `mission.md` with goal, scope, and constraints
3. Create a `context.md` file containing all relevant background, previous corrections, and session transcript excerpts
4. Dispatch using:
   ```bash
   droid exec --mission --auto high \
     --append-system-prompt-file ~/.factory/missions/<name>/context.md \
     -f ~/.factory/missions/<name>/mission.md
   ```
5. Monitor the orchestrator process and new sessions in `~/.factory/sessions/`

## Key Rules
- Always include full relevant context via `--append-system-prompt-file`
- Use `--auto high` or `--skip-permissions-unsafe` when running missions
- The orchestrator will propose, accept, then spawn workers
- Monitor for `start-mission-run` and worker session creation

## Model Selection Rule (absorbed from droid-mission-execution)
When user specifies a particular model family for mission work (especially coding-plan or high-reasoning variants), apply it to **orchestrator + worker + validator** unless explicitly told otherwise.

Example dispatch with model override:
```bash
droid exec --mission --auto high \
  --model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
  --worker-model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
  --validator-model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
  --append-system-prompt-file context.md \
  -f mission.md
```

## Stuck / Paused Mission Diagnosis (before restarting anything)
1. Newest dir under `~/.factory/missions/` (UUID; mtime wins)
2. Read `state.json` — `paused` means no feature advance even if `droid` PIDs burn CPU
3. Tail `progress_log.jsonl` — last `worker_completed` / `mission_paused` / cancelled tools
4. Parse `features.json`: DONE vs READY (preconditions met) vs BLOCKED
5. Cross-check `git log` + `handoffs/` — do not redo committed work
6. Sessions: `~/.factory/sessions/<cwd-slug>/<sessionId>.jsonl` (orchestrator id often = mission dir name)

Alive droid + `state: paused` + session "cancelled by user" = stuck UI, not active progress.

## Hermes Takeover (user-requested)
1. Run diagnosis; pick first READY feature (or incomplete in-flight)
2. Read mission `skills/<skillName>/SKILL.md` + architecture + VAL-* for that feature
3. Inspect workspace commits before coding
4. Implement + verify with mission gates (`./gradlew :mod:test`, vitest, etc.)
5. Append `hermes_takeover` line to `progress_log.jsonl` (do not fake droid handoff JSON)
6. Leave `state.json` alone unless Factory resume API is known; report status
7. Commit/push only when asked (user may require author `@aegntic` + push per feature)

Explicit "take over" overrides the default "dispatch only" rule.

## Parallel E2E Completion Swarms
When user wants the rest of a multi-module mission finished fast ("complete e2e", "swarms", "compound engineer"):

1. Map READY features from `features.json` by **module ownership** (`android-app/**`, `workers-backend/**`, `core/**`)
2. Dispatch **one leaf agent per module tree** (no path overlap)
3. Prompt pins: ONLY that tree; never stage unrelated dirty deletes; verify; commit+push **if asked**
4. Chain dependent same-package features in one agent (e.g. m1+m2 core)
5. Parent: re-read touched files, combined gates, cross-module glue

Details: `references/parallel-mission-e2e-swarms.md`.

## Common Pitfalls
- Running complex work in chat when the user wanted a mission dispatch
- Dispatching without full conversation context (orchestrator starts blind)
- Not monitoring session creation after dispatch
- Re-implementing committed work — always `git log` / `git diff --stat` first
- Treating high-CPU `droid` as "working" when `state.json` is `paused` and progress is frozen
- Re-dispatching the whole mission after pause instead of next READY feature
- Kotlin JUnit 5: `fun t() = runBlocking { ... }` returns non-Unit → tests **skipped** silently; use `fun t() { runBlocking { ... } }`
- Parallel agents on overlapping paths → race commits; isolate by module tree
- `git add` whole repo while dirty with unrelated deletes — always path-scoped staging
- Workers Vitest + D1: concurrent files + isolated storage can flake on `.sqlite-shm`; sequential + `d1Persist: false` when that pattern already works
- Workers local e2e: `ensureSchema` only on queue/cron → empty D1 and SMS 500; init schema on **fetch** too (see `android-workers-local-e2e.md`)
- OpenRouter: free named models often 429; use `openrouter/free` for local; chat-smoke the key (models GET alone lies)
- Android outbound: reinstall/pm clear rotates deviceId → orphan undelivered rows; PollWorker needs a **one-shot** on start, not only 15m periodic
- Compose e2e: uiautomator dump + bounds tap; `adb emu sms send` for client path
- First install: walkthrough + static demo chat → name (+ optional profile photo) onboarding; persona defaults in code; multi-field persona is Settings-later
- Bottom CTA under soft keyboard: dismiss IME (`KEYCODE_BACK`) before tap or automation misses Start/Continue
- Play / adult-admin: public store needs Path A packaging; residual adult or “undetectable AI” copy kills review — see `product-path-a-play-vs-adult.md`
- Age verification for production send/deposit: L2 vendor KYC server-side, not checkbox alone

## Fallbacks
- If Hermes `delegate_task` fails due to provider spending/credit errors, fall back to direct parallel workstreams. See `references/hermes-delegation-fallback.md`.
- Paused/stuck mission + user wants progress: Hermes takeover of next READY feature, not blind re-exec.

## References
- `references/mission-dispatch-pattern.md` — detailed dispatch sequence and monitoring steps
- `references/mission-stuck-diagnosis-takeover.md` — stuck signals, READY map, takeover checklist
- `references/parallel-mission-e2e-swarms.md` — module-isolated swarms + push-per-completion
- `references/android-workers-local-e2e.md` — emulator + wrangler user-path e2e, D1 schema, OpenRouter free, PollWorker, first-install walkthrough/demo
- `references/product-path-a-play-vs-adult.md` — Play vs adult-admin risk, age gate L2+, SMS/payment paths
- `references/cloakbrowser-headed-missions.md` — CloakBrowser + Tilix for headed Google auth
- `references/hermes-delegation-fallback.md` — delegate_task credit failures
- `references/factory-mission-verification-patterns.md` — verification patterns
