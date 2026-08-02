# Ponytail Lite (Hermes Default)

## User Preference (Embedded)
User explicitly changed the default so that ponytail starts in "lite" rather than "full" / on-by-default in Hermes sessions.

This is the preferred starting level for response style.

## Hermes Configuration Steps
1. Ensure the ponytail plugin is enabled (in `~/.hermes/config.yaml`):
   ```yaml
   plugins:
     enabled:
       - ponytail
   ```

2. Set the default to lite using one of:
   - `~/.config/ponytail/config.json` (recommended for cross-agent):
     ```json
     {
       "defaultMode": "lite"
     }
     ```
   - Or append to `~/.hermes/.env`:
     ```
     PONYTAIL_DEFAULT_MODE=lite
     ```

3. Changes take effect on new sessions (restart Hermes or `/reset`).

The mechanism lives in `~/.hermes/plugins/ponytail/` (its README and AGENTS.md define the levels: lite | full | ultra | off).

## Lite Response Shape
- Lead with code / the deliverable / artifact.
- Follow with at most three short lines using the exact format:
  `[code-ref] → skipped: [X], add when [Y].`
- No em-dashes anywhere.
- Apply the ladder: stop at first rung that holds (YAGNI, already exists, stdlib, etc.).
- Deletion over addition; shortest working diff.
- Embed corrections like this one into rules rather than one-off memory.

## Session Origin
User instruction: "instead of ponytail on by default in hermes, have it start in lite"
Action taken: wrote config files to enforce.

See core SKILL.md for additional rules (no filler, match register, cloakbrowser preference, skip-nothing exception).
