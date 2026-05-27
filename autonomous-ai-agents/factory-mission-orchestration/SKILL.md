---
name: factory-mission-orchestration
description: "How to properly dispatch, monitor, and complete complex multi-step autonomous work using the Factory droid mission system."
version: 1.0.0
---

# Factory Mission Orchestration

## Core Principle
For any non-trivial, multi-step autonomous task, **do not attempt to execute it directly in the current session**. Dispatch it through the Factory droid mission system with full relevant context so the orchestrator has the complete picture.

## When to Use
- Complex feature development or skill creation
- Tasks requiring multiple workers or validation steps
- Work that benefits from parallel execution and structured oversight
- Any task where the user has previously indicated "use missions" or "dispatch via droid"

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

## Common Pitfalls
- Running complex work directly in the current chat instead of dispatching
- Dispatching without the full conversation context (orchestrator starts blind)
- Not monitoring session creation after dispatch

## References
- `references/mission-dispatch-pattern.md` — detailed dispatch sequence and monitoring steps
- `references/cloakbrowser-headed-missions.md` — CloakBrowser + Tilix pattern for missions requiring visible headed Google auth
