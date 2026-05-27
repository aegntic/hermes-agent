---
name: openclaw-npm-update-fix
description: Fix OpenClaw update failures caused by npm global prefix/permission issues, especially `openclaw update` failing with EACCES mkdir under `/usr/lib/node_modules/openclaw`. Use when OpenClaw update/install hits npm EACCES, root-owned global package paths, or the user is tempted to use sudo for OpenClaw npm updates.
---

# OpenClaw npm update permission fix

Use this when `openclaw update` fails with npm `EACCES`, especially paths like `/usr/lib/node_modules/openclaw`.

## Root cause pattern

OpenClaw may be installed in the user's npm-global tree while npm's global prefix is misconfigured to `/usr`. Then `openclaw update` tries to write to root-owned `/usr/lib/node_modules/openclaw` and fails.

Do not default to sudo. Sudo can create mixed root/user npm ownership and cause more permission rot.

## Investigation

Run:

```bash
command -v openclaw
realpath "$(command -v openclaw)"
openclaw --version 2>/dev/null || true
npm -v
npm config get prefix
npm root -g
stat -c '%U:%G %a %n' /usr/lib/node_modules 2>/dev/null || true
stat -c '%U:%G %a %n' ~/.npm-global ~/.npm-global/bin ~/.npm-global/lib 2>/dev/null || true
find ~/.npm-global -maxdepth 3 -type d -name 'openclaw' -printf '%p\n' 2>/dev/null | head
```

Expected bad state:

- `command -v openclaw` points to `~/.npm-global/bin/openclaw`
- `realpath` points to `~/.npm-global/lib/node_modules/openclaw/openclaw.mjs`
- `npm config get prefix` returns `/usr`
- update error mentions `/usr/lib/node_modules/openclaw`

## Fix

Set npm's user global prefix back to the user-owned tree and rerun update:

```bash
npm config set prefix "$HOME/.npm-global"
npm config get prefix
openclaw update
```

## Verify

```bash
openclaw --version
npm config get prefix
command -v openclaw
realpath "$(command -v openclaw)"
```

Good state:

- prefix: `$HOME/.npm-global`
- openclaw path: `$HOME/.npm-global/bin/openclaw`
- realpath: `$HOME/.npm-global/lib/node_modules/openclaw/openclaw.mjs`
- `openclaw update` reports `Update Result: OK` and restarts the daemon

## Notes

- If the user's shell PATH does not include `$HOME/.npm-global/bin`, add it to the shell profile after confirming the installed binary location.
- If files inside `$HOME/.npm-global` are root-owned from prior sudo usage, repair ownership with explicit user approval before running: `sudo chown -R "$USER:$USER" "$HOME/.npm-global" "$HOME/.npm"`.
- If OpenClaw is truly installed system-wide and the user intentionally wants system-wide npm packages, sudo may be appropriate, but that is not the preferred setup for this user's environment.
