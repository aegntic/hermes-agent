---
name: hermes-leverage
description: "Best practices for using Hermes Agent as a resource from another agent session (factory-droid, sub-agents, or external MCP clients). Covers MCP exposure, delegation patterns, profile isolation, and command reference."
version: 1.0.0
author: Hermes + user
---

# Hermes as a Resource for Factory-Droid Sessions

This skill teaches any Hermes instance (or compatible agent) how to best leverage another Hermes instance as a powerful subordinate or peer resource.

## Core Integration Methods

### 1. MCP Server Mode (Recommended for persistent access)
Start the target Hermes as an MCP server:
```bash
hermes mcp serve -v
```
- Exposes full toolset, skills, memory, and conversation state over MCP.
- Other sessions add it with:
  ```bash
  hermes mcp add hermes-peer --url http://localhost:PORT
  ```
- Verify with `hermes mcp test hermes-peer`
- Tools from the peer become available in the current session after `/reset` or new conversation.

### 2. Delegation (`delegate_task`)
Use when you need isolated, bounded sub-tasks without full MCP overhead:
- Single task: `delegate_task(goal="...", context="...", toolsets=["terminal", "file"])`
- Batch parallel: pass `tasks=[...]` array.
- Roles: use `leaf` for focused workers, `orchestrator` only when nesting is required.
- Always pass explicit `context` with file paths, errors, and constraints.

### 3. Profiles for Isolation
Create dedicated profiles so the factory-droid can spawn clean Hermes instances:
```bash
hermes profile create factory-worker --clone-all
hermes profile use factory-worker
```
Each profile has its own config, skills, memory, and sessions.

### 4. Direct CLI Spawning (tmux / background)
For long-running autonomous work:
```bash
terminal(command="tmux new-session -d -s droid-worker 'hermes -w'")
terminal(command="sleep 5 && tmux send-keys -t droid-worker -l 'Build the API' Enter")
```
Use worktree mode (`-w`) when editing code to avoid git conflicts.

**prompt_toolkit CLIs:** always `send-keys -l '…'` then `Enter`. Never `paste-buffer` (bracketed paste breaks multi-line Enter submit). Prove control while detached; attach Tilix only for a human-visible pane. Hermes TUI has no split API. See also skill `vibe-trading-ops` / `references/prompt-toolkit-tmux.md`.

## Recommended Patterns

- **Short bounded tasks** → `delegate_task`
- **Persistent tool access** → `hermes mcp serve` + `hermes mcp add`
- **Long autonomous missions** → tmux + `hermes` in background with `notify_on_complete`
- **Multi-agent collaboration** → Kanban board (`hermes kanban`) + multiple profiles
- **Knowledge transfer** → Load this skill in the target session with `/skill hermes-leverage`

## Key Commands Reference (for the droid)

| Goal                        | Command                                      |
|----------------------------|----------------------------------------------|
| View current model         | `hermes config show`                         |
| Change model               | `hermes model`                               |
| List/enable tools          | `hermes tools`                               |
| Install skill              | `hermes skills install <id>`                 |
| Add MCP server             | `hermes mcp add NAME --url ...`              |
| Check MCP status           | `hermes mcp list`                            |
| Create isolated profile    | `hermes profile create NAME --clone-all`     |
| Run cron / scheduled work  | `hermes cron create ...`                     |
| Full health check          | `hermes doctor --fix`                        |

## Context & Memory Sharing

- Use `--pass-session-id` when spawning to keep conversation continuity.
- Share memory via Honcho or built-in memory provider.
- For factory-droid orchestration, keep a central "mission" note in `hermes memory` or a dedicated Notion/Linear project.

## Delegation Model Routing

`delegate_task` supports model/provider overrides, but **only at the delegation configuration level**:

- Set via `hermes config set delegation.model ...` and `delegation.provider`.
- All children spawned in a single `delegate_task` call (whether single or batch) inherit the same delegation credentials/model.
- The `tasks` array does **not** currently accept a per-task `model` key — only `goal`, `context`, `toolsets`, `role`, `acp_command`, and `acp_args`.

Workarounds:
- Use separate `delegate_task` calls when different models are required.
- Or configure `delegation.*` once for a whole class of work.

The underlying `_build_child_agent` already accepts a `model` parameter, so per-task support is a small future extension if needed.

## Safety & Best Practices

- Always pass explicit `context` when delegating — never rely on implicit memory.
- Use `--yolo` or `approvals.mode: off` only for trusted, low-risk sub-agents.
- Prefer profiles over global config when running multiple concurrent droids.
- After adding MCP servers or skills, issue `/reset` in the consumer session.

Load this skill in any session that needs to orchestrate or collaborate with Hermes instances.