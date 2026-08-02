#!/usr/bin/env bash
# ce — Hermes-native dispatcher for compound-engineering skills.
# Mirrors the /ce-* slash commands referenced inside CE skill docs,
# routed through the Hermes skill runner instead of Claude Code.
# Install to ~/.local/bin/ce and chmod +x.
set -euo pipefail
name="${1:-}"; shift || true
[ -z "$name" ] && { echo "Usage: ce <skill> [args...]" >&2; exit 1; }
skill="compound-engineering/ce-${name}"
if command -v hermes >/dev/null 2>&1; then
  exec hermes skill "${skill}" "$@"
fi
skill_dir="$HOME/.hermes/skills/${skill}"
[ -f "$skill_dir/SKILL.md" ] && exec "${PAGER:-cat}" "$skill_dir/SKILL.md"
echo "Unknown CE skill: ${name}" >&2; exit 2
