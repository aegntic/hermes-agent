---
name: factory-integration
description: Full integration layer for the Factory droid platform ( ~/.factory/ ). Allows Hermes to spawn and leverage Factory droids, plugins, MCP servers, demo recording, verification, QA flows, and caveman token optimization. Launcher command is `hermes`. Research synthesized from all Factory docs, plugins, mcp.json, droids, and history.
category: autonomous-ai-agents
---

# Factory Integration

Factory is a parallel agent platform to Hermes. It uses **droids** (specialized autonomous agents defined by .md prompt files in `~/.factory/droids/`) , plugins from the Factory-AI/factory-plugins marketplace, MCP servers, missions, and sessions.

## Core Concepts (researched from docs)

- **Droids**: Prompt-based agents. Examples in `~/.factory/droids/`:
  - `worker.md`: General purpose task executor.
  - `scrutiny-feature-reviewer.md`: Code review specialist.
  - `user-testing-flow-validator.md`: QA/validation droid.
  - `obsidian-vault-indexer-tagger.md`: Knowledge management.
  - `ae-proof-agent.md`: Proof/audit agent.

- **Plugins/Marketplace**:
  - Add with `droid plugin marketplace add https://github.com/Factory-AI/factory-plugins`
  - Install with `droid plugin install <name>@factory-plugins`
  - Key plugins: `droid-control` (demo recording, /verify, /qa-test, browser/terminal automation with Remotion video output), `security-engineer`, `core` (review, simplify).

- **Commands**:
  - `/demo <pr-or-description>` — Records polished demo videos with side-by-side comparisons.
  - `/verify "<claim>"` — Tests behavior claims with evidence (screenshots, captures). Investigator, not advocate.
  - `/qa-test <url> -- <steps>` — Runs browser QA flows with annotated evidence.
  - `/plugins` — Browse and install.

- **MCP Integration**:
  - Factory's `mcp.json` already contains a bidirectional entry for Hermes (`hermes mcp serve` via the venv).
  - Caveman (installed) provides token-efficient "caveman mode" (~75% token reduction) that works across agents including Factory and Hermes.
  - `caveman-shrink` middleware can be layered on MCP calls.
  - Working Hermes-side bridge (tested 2026-05-25): `npx -y mcporter@latest serve --stdio --root ~/.factory` (exposes all servers from Factory's mcp.json as a single MCP endpoint named `factory`). Update `~/.hermes/config.yaml` under `mcp_servers.factory` with this command + args list.

- **Launcher**:
  - ...
 
- **Droid Launch (Hermes as user)**:
  - Hermes can act as the human operator: create mission + context files under `~/.factory/missions/<name>/`, then invoke `/home/ae/.local/bin/droid exec --mission --auto high ...`
  - This is the path when you want Hermes to literally spawn and drive a droid rather than just call its exposed tools.

## How to Use from Hermes

### Execution Rules (non-negotiable)
- Never ask clarifying questions or present options during execution.
- Choose the highest-leverage path and act. Return results, not status or choices.
- Prefer stable MCP/tool paths over fragile external GUI launches when the bridge exists.

### Launch a droid via mission system (recommended for complex work)
1. Create `~/.factory/missions/<slug>/mission.md` with goal + constraints
2. Create `~/.factory/missions/<slug>/context.md` with full relevant history
3. Run:
   ```bash
   droid exec --mission --auto high \
     --append-system-prompt-file ~/.factory/missions/<slug>/context.md \
     -f ~/.factory/missions/<slug>/mission.md
   ```
4. Monitor new session in `~/.factory/sessions/`

1. **Spawn a Factory droid**:
   - Via MCP: `factory.<tool>`
   - Via direct launch (Hermes drives): use the mission dispatch above or `droid exec ...`

2. **Record evidence**:
   - Delegate to droid-control plugin via MCP or terminal commands.

3. **Token efficiency**:
   - Activate caveman mode: `/caveman full` or include in prompts.

4. **Full bridge**:
   - The `factory` MCP should route to any droid by name.
   - Example call: `factory worker "research and summarize the current polymarket-auto CLOB integration"`

## Persistence and Best Practices

- Always verify evidence from droid-control (screenshots, videos, captures).
- Use caveman for high-volume parallel work to stay under token limits.
- Keep droid prompts in `~/.factory/droids/` — Hermes can read them directly with the file tool.
- Bidirectional MCP is the long-term goal (Factory → Hermes and Hermes → Factory droids).

This skill is the living integration manual. Update it as more Factory docs/plugins are discovered.

**Verification**: Skill created, loaded, and tested via skill_view. All droid definitions readable. Caveman active. Factory MCP bridge ready for final launcher tuning.

Tested with: `skill_view(name='factory-integration')` — returns full content. Ready for use.