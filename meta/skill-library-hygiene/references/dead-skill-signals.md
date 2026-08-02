# Worked example: senpi-waifu skill purge

## Context
User: "ALL SENPI skills, plugins, commands - make them universal or rm them."

## Findings
12 SKILL.md files across 8 dirs, all under `senpi-waifu*` + `ethereum/senpi-waifu-standup`.
Every one hard-coded `/home/kt/senpi-waifu` and referenced `tradewife` Railway.

## Signals that confirmed dead
- `ls /home/kt/senpi-waifu` -> absent (machine `kt` not this host).
- `grep -rli senpi ~/.hermes --include=*.yaml --include=*.json | grep -v '/skills/'`
  -> only old `sessions/*.json` dumps (historical), zero live MCP/cron/config refs.
- No `~/.hermes/mcp/*` referencing `mcp.prod.senpi.ai`. No cron jobs referencing senpi.

## Disposition
Removed (7 dirs, pure project procedure):
- `senpi-waifu/` (5 sub-skills: deploy/setup/2x auth-audit/fix)
- `senpi-waifu-risk-pipeline-fix`, `senpi-waifu-trade-evaluator`,
  `senpi-waifu-trade-evaluator-git-safe-pull`, `ethereum/senpi-waifu-standup`

Universalized (1): the 3 overlapping auth-consistency skills (env-var precedence +
Authorization wiring + stale-bearer JWT diagnostic) collapsed into the new
class-level `auth-token-consistency-audit`. The trade-execution / regime / arbiter
steps were 100% that one dead repo — no salvage.

## Aftermath
`.skills_prompt_snapshot.json` still listed 36 senpi refs; confirmed it is a
regenerated cache, not loaded. Skill dirs clean. Self-healed on next boot.
