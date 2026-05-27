# Mission Dispatch Pattern (May 2026)

## Recommended Dispatch Form

```bash
droid exec --mission --auto high \
  --model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
  --worker-model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
  --validator-model custom:GLM-5.1-[Z.AI-Coding-Plan-Pro]-1 \
  --append-system-prompt-file ~/.factory/missions/<name>/context.md \
  -f ~/.factory/missions/<name>/mission.md
```

## Context File Structure

`context.md` should contain:
- Mission objective restated
- Key technical constraints discovered in the session
- Model preference (when user has expressed one)
- Standing workflow instructions (e.g., "Hermes controls Zed, not the reverse")
- Any environment-specific details that are stable

## Monitoring Commands

```bash
# Watch main process
process poll <session_id>

# Watch progress
tail -f ~/.factory/logs/droid-log-single.log | grep -E "mission|worker|StartMissionRun"

# Watch new mission directories
watch -n 5 'find ~/.factory/missions -maxdepth 1 -type d -mmin -5'
```

## Common Failure Mode

Orchestrator accepts mission but stalls in proposal phase when using default Claude models. Forcing GLM-5.1 Coding Plan Pro (or equivalent high-reasoning coding model) across all three roles resolves the stall.