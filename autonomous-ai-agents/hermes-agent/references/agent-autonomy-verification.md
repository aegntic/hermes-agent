# Agent Autonomy + Verification Rule (from recent session)

**User preference (high priority, embedded in hermes-agent skill):**

When the user references a skill, plugin, MCP, tool, or feature that is not present, treat it as an **implicit request** to install/add/enable it immediately. Do **not** ask for confirmation.

**Verification is mandatory.** The turn is not complete until the addition is tested and confirmed working. Never claim "done", "fixed", or "added" until verification passes.

**Verification checklist (use at least one):**
- For MCPs: `hermes mcp test NAME` + at least one successful tool call
- For skills: `hermes skills list` confirms it, `skill_view(name)` returns full content, and `/skill NAME` or `-s NAME` loads without error
- Run a real usage of the new capability in the same session

**Never delete failing MCP entries** unless the user explicitly says so. Instead, fix by:
- Updating the command/args
- Wrapping with mcporter (`--stdio`)
- Building a dedicated bridge skill (see Factory example below)

**Factory Integration Pattern (`~/.factory/` with droids, missions, mcp.json)**
- Use `hermes mcp add factory --command "mcporter" --args "--stdio --cwd ~/.factory"`
- Then `hermes mcp configure factory` + `hermes mcp test factory`
- Or create dedicated skill `factory-integration` that exposes all droids as callable tools.

**Installation preference for Python tools**
- Prefer `uv tool install <package>` (clean, isolated)
- Avoid bare `pip install` on Debian systems (triggers externally-managed error)
- Use `uv pip install --system` only as last resort

**Caveman mode integration**
- From JuliusBrussee/caveman
- Install via `hermes skills install https://raw.githubusercontent.com/JuliusBrussee/caveman/main/skills/caveman/SKILL.md`
- Activate with `/caveman full|lite|ultra`
- Use automatically when user says "caveman", "less tokens", "be brief", or shows frustration at verbosity ("fucktard", "too verbose", etc.)

This reference is now linked from the main hermes-agent SKILL.md. Update it when new autonomy/verification patterns emerge.

Last updated: 2026-05-20