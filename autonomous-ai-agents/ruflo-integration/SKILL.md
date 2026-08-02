---
name: ruflo-integration
description: "Run ruflo CLI commands through Hermes with structured helpers and slash commands. Provides agent/swarm/memory/MCP/autopilot management via ruflo v3."
---
# Ruflo Integration Skill

Run ruflo CLI commands through Hermes with structured helpers and slash commands.

## Trigger Conditions
- User mentions "ruflo" with a command intent
- User invokes `/ruflo` slash command
- User asks to run ruflo commands through Hermes

## Commands Reference

### Core Commands
- `ruflo init` — Initialize ruflo in current directory
- `ruflo start` — Start orchestration system
- `ruflo status` — Show system status
- `ruflo agent <subcommand>` — Agent management (spawn, list, stop, etc.)
- `ruflo swarm <subcommand>` — Swarm coordination (init, spawn, status, etc.)
- `ruflo memory <subcommand>` — Memory management (store, search, recall)
- `ruflo task <subcommand>` — Task management (create, list, assign, complete)
- `ruflo session <subcommand>` — Session management
- `ruflo mcp <subcommand>` — MCP server management (start, stop, status)
- `ruflo hooks <subcommand>` — Self-learning hooks system

### Advanced Commands
- `ruflo neural <subcommand>` — Neural patterns, MoE, Flash Attention
- `ruflo security <subcommand>` — Security scanning, CVE detection
- `ruflo performance <subcommand>` — Profiling, benchmarking
- `ruflo embeddings <subcommand>` — Vector embeddings, semantic search
- `ruflo hive-mind <subcommand>` — Queen-led consensus coordination
- `ruflo ruvector <subcommand>` — RuVector PostgreSQL Bridge
- `ruflo guidance <subcommand>` — Guidance Control Plane
- `ruflo autopilot <subcommand>` — Persistent swarm completion

### Utility Commands
- `ruflo config <subcommand>` — Configuration management
- `ruflo doctor` — System diagnostics
- `ruflo daemon <subcommand>` — Background daemon management
- `ruflo workflow <subcommand>` — Workflow execution
- `ruflo analyze <subcommand>` — Code analysis
- `ruflo route <subcommand>` — Intelligent task routing
- `ruflo providers <subcommand>` — AI provider management
- `ruflo plugins <subcommand>` — Plugin management
- `ruflo deployment <subcommand>` — Deployment management
- `ruflo claims <subcommand>` — Claims-based authorization
- `ruflo issues <subcommand>` — Collaborative issue claims
- `ruflo process <subcommand>` — Background process management
- `ruflo appliance <subcommand>` — RVFA appliance management
- `ruflo cleanup` — Cleanup project artifacts

### Global Options
- `-h, --help` — Show help
- `-V, --version` — Version
- `-v, --verbose` — Verbose output
- `-Q, --quiet` — Quiet output
- `-c, --config <path>` — Config file path
- `--format <text|json|table>` — Output format
- `--no-color` — Disable colors
- `-i, --interactive` — Interactive mode

## Slash Command Menu

Registered via `quick_commands` in `~/.hermes/config.yaml` — zero-token exec commands that run directly without LLM call.

### /ruflo
Base ruflo CLI — pass any args: `/ruflo agent list --format json`

### /ruflo:status
`ruflo status`

### /ruflo:agent-list
`ruflo agent list`

### /ruflo:agent-spawn
`ruflo agent spawn -t coder` — add flags: `/ruflo:agent-spawn -t researcher --name my-agent`

### /ruflo:swarm-init
`ruflo swarm init --v3-mode` — add flags: `/ruflo:swarm-init --agents 10`

### /ruflo:swarm-status
`ruflo swarm status`

### /ruflo:memory-search
Wrapper script handles args: `/ruflo:memory-search "auth patterns"` → `ruflo memory search -q "auth patterns"`

### /ruflo:mcp-start
`ruflo mcp start`

### /ruflo:mcp-stop
`ruflo mcp stop`

### /ruflo:mcp-status
`ruflo mcp status`

### /ruflo:autopilot-start
`ruflo autopilot start`

### /ruflo:autopilot-stop
`ruflo autopilot stop`

### /ruflo:doctor
`ruflo doctor`

### /ruflo:daemon-start
`ruflo daemon start`

### /ruflo:config-list
`ruflo config list`

## Helper Functions

### run_ruflo(command, args, options={})
Run a ruflo command with structured args and options.
```python
run_ruflo("agent", ["spawn", "-t", "coder"], {"format": "json", "verbose": true})
```

### ruflo_agent_spawn(type, name=None, interactive=False)
Spawn an agent of given type.

### ruflo_swarm_init(v3_mode=False, agents=5)
Initialize a swarm.

### ruflo_memory_search(query, limit=10)
Semantic memory search.

### ruflo_mcp_start()
Start MCP server.

### ruflo_autopilot_start()
Start autopilot mode.

## Verification
After running commands, verify with:
- `ruflo status --format json` — parse JSON for status checks
- `ruflo agent list --format json` — parse agent list
- Check exit code: 0 = success, non-zero = error

## Pitfalls
- ruflo daemon must be running for background operations (`ruflo daemon start`)
- MCP server needs to be started separately (`ruflo mcp start`)
- V3 mode requires `ruflo swarm init --v3-mode` first
- Interactive mode (`-i`) blocks terminal — use background delegation for long runs
- JSON output (`--format json`) is best for parsing in scripts
- Daemon runs on Node.js — ensure Node.js is available
- **Slash commands (`/ruflo:*`) only work inside Hermes interactive sessions** — they are registered in `quick_commands` but execute via the TUI. For CLI/script use, call the wrapper script directly: `~/.hermes/scripts/ruflo-wrapper.sh <cmd> [args]`
- `ruflo doctor` will warn about: disk space (if >90%), missing API keys (ANTHROPIC_API_KEY for agent execution), MCP servers not found (ruflo itself not in MCP registry), optional packages (agentic-flow, aidefence) — these are expected and non-blocking
- Memory operations use semantic/vector search (384-dim embeddings) — first store creates the index
- Autopilot reads tasks from multiple sources: `team-tasks`, `swarm-tasks`, `file-checklist` — ensure tasks exist in one of these for autopilot to process

## Support Files

| Path | Purpose |
|---|---|
| `scripts/ruflo-wrapper.sh` | Shell wrapper for arg passthrough in quick_commands |
| `scripts/ruflo_helper.py` | Python module for programmatic ruflo calls with JSON parsing |
| `references/slash-commands.md` | Full slash command reference table |
| `references/quick-commands-config.yaml` | Config snippet for quick_commands registration |

Load helpers in skills:
```python
from scripts.ruflo_helper import ruflo_agent_spawn, ruflo_swarm_init, ruflo_memory_search

result = ruflo_agent_spawn("coder", format_json=True)
if result["success"]:
    agent = result["parsed_json"]
```
- **Hermes `quick_commands` `exec` type does NOT pass user args** — use wrapper script at `~/.hermes/scripts/ruflo-wrapper.sh` for commands needing arg passthrough (agent-spawn, swarm-init, memory-search, config-get, config-set)
- Tilde (`~`) in `quick_commands.command` expands to `$HOME` at runtime

## References
- `references/slash-commands.md` — Full slash command table with examples
- `scripts/ruflo-wrapper.sh` — Arg-passthrough wrapper script