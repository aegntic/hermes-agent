---
name: hermes-plugin-install
description: Install, enable, and verify Hermes plugins from GitHub repos or other sources. Use when the user asks to install, add, enable, or reinstall a Hermes plugin, skill bundle, or slash-command collection. Covers repo-based install, restart semantics, and post-install checks.
---

# Hermes Plugin Install

Use the Hermes plugin CLI instead of manual file copies. It handles clone, config, enable flag, and metadata.

## Steps

1. `hermes plugins install <owner/repo> --enable`
2. `hermes gateway restart`
3. `hermes plugins list | grep -i <name>` to verify status `enabled`.

## Rules

- Always pass `--enable` on first install when the user requested installation without qualification.
- Run restart only after successful install; if the install output already reports plugin as enabled, still run `hermes gateway restart` so runtime picks it up.
- Do not grep plugin output for secrets or API keys.
- If CLI fails, surface the exact error, then check `~/.hermes/plugins/` or project docs. Do not invent alternative install commands from repo README unless the native CLI path is missing.

## Pitfalls

- README often lists harness-specific commands (`copilot plugin install`, `cli-anything`, etc.). For Hermes, prefer the Hermes CLI above those.
- Some plugins note that shared gateways may need access-control updates; only mention this if the user operates a shared Hermes gateway.

## Evidence

- `references/ponytail-install.md` records the actual successful run for the DietrichGebert/ponytail plugin on this environment.
