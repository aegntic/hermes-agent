---
name: cli-anything
description: Turn any CLI tool into an AI-agent-native skill with automatic SKILL.md generation. Includes CLI-Hub package manager.
version: 1.0.0
category: autonomous-ai-agents
---

# CLI-Anything — Making ALL Software Agent-Native

Bridges the gap between AI agents and CLI tools. Automatically generates SKILL.md files for any command-line tool so agents can use them without manual documentation.

## Install

**Preferred method (UV — user default):**
```bash
uv tool install cli-anything-hub
```

This installs `cli-hub` into an isolated environment (`~/.local/bin/cli-hub`).

Fallback:
```bash
pip install cli-anything-hub
```

**Note:** On Debian-based systems (externally managed Python), `uv tool install` or `uv pip install --system` avoids permission/PEP 668 errors.

## What It Does

1. **Wraps any CLI tool** into an agent-callable format
2. **Auto-generates SKILL.md** from --help output and man pages
3. **CLI-Hub registry** — browse, install, and manage community-built CLI wrappers

## Usage

### Browse available CLIs
```bash
cli-hub search <tool-name>
cli-hub list
```

### Install a CLI wrapper
```bash
cli-hub install <name>
```

### Generate a wrapper for any tool
```bash
cli-anything generate <cli-command>
```

## MCP Integration (Hermes)

After generating/installing a wrapper:

```bash
# Option 1: Direct MCP
hermes mcp add factory-droid --command "factory-droid"

# Option 2: Via mcporter (most reliable for arbitrary CLIs)
hermes mcp add factory-droid --command "mcporter --stdio factory-droid"
hermes mcp test factory-droid
hermes mcp configure factory-droid
```

Then `/reload-mcp` or start new session. This makes the CLI available as tools/slash commands.

**Custom skills not loading** (skill-creator, etc.):
- `hermes skills list`
- `hermes skills config` (platform enablement)
- `/reload-skills` or `hermes -s skill-creator`
- New skills require explicit load or curator approval in some profiles.

## Pitfalls
- `pip install` often fails on modern Ubuntu due to externally-managed Python — always prefer `uv tool install`.
- `cli-anything generate` command is not always present; `cli-hub` is the primary interface.
- Many specialized wrappers (`cli-anything-notebooklm`, `cli-anything-browser`, etc.) already exist in the environment.

## Example: Wrapping a Solana tool

```bash
cli-hub search solana
cli-hub install solana-cli
# Now Hermes can use solana-cli with full skill documentation
```

See `references/mcp-cli-wrapping.md` for Hermes MCP bridging, UV installation details, custom skill loading troubleshooting, and Factory Droid pattern.
