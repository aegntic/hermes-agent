---
name: ce-hermes-native
description: "Companion to the compound-engineering (ce-*) skills when running under Hermes Agent instead of Claude Code. Documents the Hermes-specific overrides (no /ce-update, no AskUserQuestion, CL AUDE_PLUGIN_ROOT unset) and the exact tool-install fixes (vhs, silicon, ast-grep) needed on this Linux host. Read this BEFORE running ce-setup or ce-product-pulse under Hermes so you don't re-derive the Claude-Code branches that don't apply here."
argument-hint: ""
allowed-tools:
  - Read
  - Write
  - Glob
  - Grep
  - Bash
  - AskUserQuestion
---

# CE Hermes-Native (companion, not a replacement)

The compound-engineering `ce-*` skills (`ce-setup`, `ce-product-pulse`, etc.) are
FIRST-CLASS Hermes skills — they live in `~/.hermes/skills/compound-engineering/`
and are invoked by the Hermes skill runner. Their SKILL.md bodies still assume
Claude Code. This skill records the deviations and install fixes so a future
session runs them correctly under Hermes without re-discovering the gaps.

Do NOT duplicate ce-setup / ce-product-pulse logic here. Only the Hermes diff.

## Overrides (apply whenever running any ce-* skill under Hermes)

- **No `/ce-update`.** Hermes skills update via the skill runner. Drop all
  "/ce-update" lines from outputs.
- **No `AskUserQuestion` / `ToolSearch`.** Present choices as a numbered list in
  chat, or use the `clarify` tool for real trade-off decisions. Never stall
  waiting for a blocking-question tool that isn't loaded.
- **`${CLAUDE_PLUGIN_ROOT}` is unset** by design. The "is this Claude Code?"
  probe resolves to the literal token or empty → treat as "not Claude Code",
  skip `/ce-update` and version detection, and run `bash scripts/check-health`
  WITHOUT `--version`.
- **Repo root for `.compound-engineering/` = `git rev-parse --show-toplevel`.**
  For subfolder projects that is the PARENT of cwd. The check-health script
  expects `config.local.example.yaml` there, not in cwd.
- **`npx skills add <skill> -g -y` may fail** with "PromptScript does not support
  global skill installation" under Hermes. The agent skill still lands in
  `~/.hermes/skills/<skill>` (via `~/.agents` symlink). Verify with
  `ls -d ~/.hermes/skills/<skill>`; do not re-run the failed command.

## `ce` dispatcher (optional, already installed)

A shim at `~/.local/bin/ce` maps Claude-Code-style calls to the Hermes runner:
`ce setup`, `ce product-pulse 24h`, etc. Recreate it from `references/ce-shim.sh`
if missing. `~/.local/bin` is already on PATH.

## Tool installs (from the session that made CE Hermes-native)

All succeeded. Exact commands + env fixes are in `references/install-gotchas.md`
— read it before reinstalling vhs/silicon/ast-grep on this host, because two of
them need non-obvious fixes (GOROOT for go install, xcb dev libs for silicon).

## Support files (this skill)
- `references/install-gotchas.md` — exact vhs/silicon/ast-grep install commands + the GOROOT and xcb-dev-lib fixes for this host.
- `references/ce-shim.sh` — the `~/.local/bin/ce` dispatcher source; recreate it if missing.
- `references/first-run-no-analytics.md` — how to run `ce-product-pulse` when no PostHog/Sentry/Stripe is wired (read the local store, report honestly).

## Verify after any CE setup run

```
bash ~/.hermes/skills/compound-engineering/ce-setup/scripts/check-health
# expect: ✅ All clear  7/7 tools  1/1 skills
```
