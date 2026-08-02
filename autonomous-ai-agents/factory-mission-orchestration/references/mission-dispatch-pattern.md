# Mission Dispatch Pattern (Observed May 2026)

## Standard Dispatch Command
```bash
droid exec --mission --auto high \
  --append-system-prompt-file ~/.factory/missions/<name>/context.md \
  -f ~/.factory/missions/<name>/mission.md
```

## Context File Contents
The `context.md` should contain:
- Mission objective
- Key requirements and constraints from the conversation
- Any user workflow corrections (e.g., "always use missions for complex work")
- Relevant background (existing skills, current state, tools in use)
- Desired outcomes

## Monitoring Steps
1. Poll the background droid process
2. Watch `~/.factory/logs/droid-log-single.log` for "mission proposed", "mission accepted", worker model assignments
3. Check for new sessions in `~/.factory/sessions/`
4. Look for `start-mission-run` in logs

## Observed Behavior
- Orchestrator first proposes and accepts the mission
- Sets worker model (e.g. kimi-k2.6) and validation model
- Then spawns workers (not immediate — can take time)
- Uses custom planning models during proposal phase

## Important
Never attempt to do the work directly in the current Hermes session when a mission is the correct path — **unless** the user explicitly asks Hermes to take over, unstick, or finish a paused/stuck mission. Default remains: dispatch via droid with full context.

## Stuck / frozen progress
Alive `droid` PID + high CPU is not proof of progress. Check `state.json` (`paused`), tail `progress_log.jsonl`, and session cancel events. Prefer next READY feature (or Hermes takeover) over full re-dispatch. Details: `mission-stuck-diagnosis-takeover.md`.