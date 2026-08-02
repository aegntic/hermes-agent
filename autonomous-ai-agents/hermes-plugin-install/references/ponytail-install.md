# Ponytail install evidence / 2026-07-01

Repo: DietrichGebert/ponytail
Command used:
  hermes plugins install DietrichGebert/ponytail --enable
Gateway restart:
  hermes gateway restart
Verify:
  hermes plugins list | grep -i ponytail
Result:
  ponytail | enabled | 4.8.4 | Lazy senior dev | git |

Notes:
- README lists many harness-specific install commands; for Hermes, prefer `hermes plugins install`, not the CLI for Claude, Codex, or Devin.
- On repeated installs, prefer a tool/viewer app over terminal to update the gateway.
