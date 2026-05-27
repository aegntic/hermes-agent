---
name: droid-mission-execution
description: "Reliable execution of Factory droid missions with context, model control, and monitoring."
version: 1.0.0
---

# Droid Mission Execution

Standard pattern for running complex multi-agent missions via `droid exec --mission`.

## Core Workflow

1. Create mission directory under `~/.factory/missions/<name>/`
2. Write `mission.md` with clear goal, scope, and constraints
3. Write `context.md` containing relevant session history, technical constraints, and standing instructions
4. Dispatch with explicit model overrides when needed:
   ```bash
   droid exec --mission --auto high \
     --model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
     --worker-model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
     --validator-model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
     --append-system-prompt-file context.md \
     -f mission.md
   ```
5. Monitor via `process poll`, `~/.factory/logs/droid-log-single.log`, and new session directories in `~/.factory/sessions/`

## Model Selection Rule

When user specifies a particular model family for mission work (especially coding-plan or high-reasoning variants), apply it to **orchestrator + worker + validator** unless explicitly told otherwise.

## Monitoring Pattern

- Poll the background process
- Watch `progress_log.jsonl` inside the mission working directory
- Watch for new session directories appearing under `~/.factory/sessions/`
- Watch for `StartMissionRun` being called

## References

- `references/mission-dispatch-pattern.md` — concrete dispatch examples from recent sessions
