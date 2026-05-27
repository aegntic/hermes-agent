# MCP + CLI Wrapping Patterns (Hermes)

## Installation (User Preference)
- Primary: `uv tool install cli-anything-hub`
- This registers `cli-hub` cleanly without polluting system Python.
- Avoid bare `pip install` on Debian/Ubuntu 24.04+ (externally-managed error).

## Adding as MCP
```bash
# Preferred for most CLIs
hermes mcp add <name> --command "mcporter --stdio <binary>"

# Or direct if it speaks MCP
hermes mcp add <name> --command "<binary>" --args "--stdio"
hermes mcp test <name>
hermes mcp configure <name>   # select tools
```

Follow with `/reload-mcp`.

## Custom Skill Loading Issues
Common with `skill-creator`, new MCPs, etc.:

1. `hermes skills list`
2. `hermes skills config` — ensure enabled for current platform/profile
3. `/reload-skills` in-session
4. Start with `hermes -s <skillname>`

New agent-created skills sometimes require curator pass or explicit `/skill <name>`.

## Factory-Droid Example
Target tool for Android factory/automation workflows. Use the mcporter wrapper above once binary is in PATH. If binary is in `~/bin/factory-droid` or installed via cargo/go, update the `--command` accordingly.

## Existing Wrappers in Env
- Many `cli-anything-*` tools already installed via UV (notebooklm, browser, obs-studio, mermaid, etc.).
- Check with `uv tool list | grep cli-anything`

Update this reference when new patterns or binary locations are discovered.
