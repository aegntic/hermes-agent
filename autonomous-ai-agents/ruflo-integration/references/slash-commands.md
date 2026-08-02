# Ruflo Slash Commands Reference

All commands registered in `~/.hermes/config.yaml` under `quick_commands` (type: exec). Zero-token, direct shell execution.

| Slash Command | Shell Command | Args Passed | Notes |
|---|---|---|---|
| `/ruflo` | `ruflo` | ✅ Full passthrough | Base CLI — any subcommand/flags |
| `/ruflo:status` | `ruflo status` | ❌ | Quick status check |
| `/ruflo:agent-list` | `ruflo agent list` | ❌ | List agents |
| `/ruflo:agent-spawn` | `ruflo-wrapper.sh agent-spawn` | ✅ Via wrapper | Spawn agent: `/ruflo:agent-spawn -t coder --name my-agent` |
| `/ruflo:swarm-init` | `ruflo-wrapper.sh swarm-init` | ✅ Via wrapper | Init swarm: `/ruflo:swarm-init --v3-mode --agents 10` |
| `/ruflo:swarm-status` | `ruflo swarm status` | ❌ | Swarm status |
| `/ruflo:memory-search` | `ruflo-wrapper.sh memory-search` | ✅ Via wrapper | Search: `/ruflo:memory-search "auth patterns"` |
| `/ruflo:mcp-start` | `ruflo mcp start` | ❌ | Start MCP server |
| `/ruflo:mcp-stop` | `ruflo mcp stop` | ❌ | Stop MCP server |
| `/ruflo:mcp-status` | `ruflo mcp status` | ❌ | MCP server status |
| `/ruflo:autopilot-start` | `ruflo autopilot start` | ❌ | Start autopilot |
| `/ruflo:autopilot-stop` | `ruflo autopilot stop` | ❌ | Stop autopilot |
| `/ruflo:doctor` | `ruflo doctor` | ❌ | System diagnostics |
| `/ruflo:daemon-start` | `ruflo daemon start` | ❌ | Start background daemon |
| `/ruflo:config-list` | `ruflo config list` | ❌ | List config |
| `/ruflo:config-get` | `ruflo-wrapper.sh config-get` | ✅ Via wrapper | Get config: `/ruflo:config-get some.key` |
| `/ruflo:config-set` | `ruflo-wrapper.sh config-set` | ✅ Via wrapper | Set config: `/ruflo:config-set some.key value` |

## Wrapper Script

Location: `~/.hermes/scripts/ruflo-wrapper.sh`

Handles arg passthrough for commands that need it (Hermes `exec` quick_commands don't forward trailing args).

Commands using wrapper:
- `agent-spawn` — forwards all args to `ruflo agent spawn`
- `swarm-init` — forwards all args to `ruflo swarm init`
- `memory-search` — wraps args in `-q "..."` for `ruflo memory search`
- `config-get` / `config-set` — forwards to `ruflo config get/set`

## Adding New Commands

1. Add wrapper case to `ruflo-wrapper.sh` if args needed
2. Register in `~/.hermes/config.yaml`:
   ```bash
   hermes config set quick_commands.ruflo:new-cmd.type exec
   hermes config set quick_commands.ruflo:new-cmd.command "ruflo-wrapper.sh new-cmd"
   ```
3. Update this reference table.