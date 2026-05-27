# Factory Integration Notes (Hermes ↔ Factory)

## Core Pattern
`~/.factory/` is a full Factory agent platform (droids = specialized agents defined as .md prompt files in `droids/`, missions, plugins from Factory-AI/factory-plugins, its own mcp.json).

User wants the *entire* Factory system available as callable tools/MCPs from Hermes.

## Working Approach (2026-05-19 session)
1. Install caveman skill (token-efficiency "caveman mode") — done via direct SKILL.md from JuliusBrussee/caveman. Now in autonomous-ai-agents/caveman. Reduces output tokens ~75% while preserving accuracy. Trigger on "brief", "less tokens", frustration at verbosity.

2. For Factory droids:
   - worker.md = general purpose delegator
   - scrutiny-feature-reviewer.md, user-testing-flow-validator.md, obsidian-vault-indexer-tagger.md, ae-proof-agent.md = specialized

Best current bridge: Create dedicated `factory` skill or MCP that can load any droid prompt on demand and delegate tasks. Use mcporter or custom stdio adapter pointed at `~/.factory/bin/` or main launcher.

## MCP Lessons
- `hermes mcp add NAME --command "mcporter" ...` often fails with "Connection closed" if the target doesn't speak MCP protocol.
- Always follow with `hermes mcp test NAME` before claiming success.
- When adding third-party skills (caveman, factory-plugins), use `hermes skills install <url-to-SKILL.md>` or the repo's install.sh. Review quarantine step.

## Preferences Embedded
- Be autonomous: if not present → install without asking.
- Verification mandatory: test + successful call required before "done".
- Do not delete failing MCPs. Fix or bridge them.
- Favor direct commands over multi-step interactive flows.

Update this file when new droid patterns or better Factory MCP launcher discovered.