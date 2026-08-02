# Swarm mode delegation patterns (HERMES-MONITOR-GROUP2 2026-06-02)

## Core loop
capture panes (tmux capture-pane -S -N) → append raw-capture.log → live-sync if present OR write delta to vault → obsidian-indexer --write rektdexter/soldexter/alpha-logs → gbrain via MCP or full path CLI → re-apply short steer to idle panes ("use alpha-meta-delegator /missions /planner spawn sub REPORT") → emit RINGMASTER REPORT HERMES-G2 delta block with evidence (subs spawned, pipelines, COORD tokens, curator runs).
- gbrain timeline-add often "Page not found" → use date YYYY-MM-DD only, or fall back to CLI without MCP.
- live-sync.sh may be missing; if absent, write delta directly to /home/ae/obsidian-alpha-vault/Logs/Pane-Deltas/YYYY-MM-DD-hermes-g2.md.
- tmux window numbers shift per session. Verify with `tmux list-windows -t <session>` before capture-pane. Reference was stale (window 1, actual often 0).

## REPORT format (user-enforced)
Always start response with:
RINGMASTER REPORT HERMES-G2 delta block:
[one-paragraph summary of meta layer + delegation + pipelines + COORD + /bg status]
Delta: [status].

## Pitfalls observed
- gbrain timeline-add often "Page not found" → use date YYYY-MM-DD only, or fall back to CLI without MCP.
- indexer relative import fail → PYTHONPATH=src python3 -c "..." or cd src first.
- gbrain not found on PATH is normal; prefer MCP or use full path /home/ae/.bun/bin/gbrain.
- live-sync tail -c 12000 panics on some logs → ignore, still feeds gbrain/vault.
- droid panes stay idle without explicit "use /missions droid-mission-execution spawn sub" steer.
- COORD tmux pane shows model tokens; capture for status.
- Cron context has NO tmux sessions. If `tmux list-sessions` fails with "No such file or directory", skip all pane-based checks (3/4/5 monitor) and report N/A. Do not attempt to create tmux from cron.
- hermes-curator binary may not exist on PATH. Check with `which hermes-curator` first; if missing, skip curator task and note gap.

## Meta layer
alpha-meta-delegator + meta-meta-prompting (created via mcp-builder) enable self-delegation loops. Re-apply every cycle to 3/4/5. curator keeps session alive.

## Evidence locations
- /home/ae/alpha-logs/3-ALPHA-EXEC/raw-capture.log etc.
- /home/ae/obsidian-alpha-vault/Logs/Pane-Deltas/
- ~/.hermes/skills/autonomous-ai-agents/alpha-meta-delegator/SKILL.md
- tmux grok-swarm:0 (HERMES-MON-G2 window)

## When to trigger
User: "CAVEMAN MODE ON" + "monitor your 3 panes" or "HERMES-MONITOR-GROUP2" or repeated "CAVEMAN." + REPORT requests.