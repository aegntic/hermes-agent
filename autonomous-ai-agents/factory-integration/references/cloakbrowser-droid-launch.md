# CloakBrowser + Droid Launch Pattern (2026-05-25 session)

When the user wants Hermes to **literally be the user** of a Factory droid (not just call MCP tools):

1. Create `~/.factory/missions/<slug>/mission.md` and `context.md`.
2. In the mission, **explicitly require CloakBrowser**:
   ```
   Use **CloakBrowser** (`/home/ae/.local/bin/cloakbrowser`) for all browser actions — headed, stealth, persistent profile mode.
   ```
3. Dispatch **in foreground** (pty) so the user can watch the headed browser sign-in / auth flow:
   ```bash
   droid exec --mission --auto high \
     --append-system-prompt-file ~/.factory/missions/<slug>/context.md \
     -f ~/.factory/missions/<slug>/mission.md
   ```
4. The droid will drive CloakBrowser for Google Pro / NotebookLM auth and leave the profile in a reusable state.

This pattern was added after the user corrected "don't run it in background, run it in cloakbrowser".

Related skill: factory-mission-orchestration (for the general dispatch rules).