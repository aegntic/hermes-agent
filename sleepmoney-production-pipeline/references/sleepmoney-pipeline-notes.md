# SleepMoney Pipeline — Session Notes (2026-05-10)

## Context
User ran `run the production server` on the SleepMoney project at `/home/ae/AE/sleepmoney/`.

## Key Discovery
There is no production web server. SleepMoney is a CLI-based multi-channel YouTube automation pipeline, not a web app.

## Current Pipeline Architecture
- **Legacy harness** (`main.py`): CLI with `discover` / `content` / `assets` / `assemble` subcommands. Uses `src/utils/llm.py` InteractiveClient that writes prompts to `agent_interaction/requests/` and blocks on `input()` for response.
- **Empire pipeline** (`scripts/research/`): Cron-driven batch system with 7 stages: intake_agent → router_agent → script_writer → voice_producer → thumbnail_generator → shorts_assembler → upload_publisher.
- **Anti-slop v3 upgrade** (`anti-slop-upgrade/`): Upgraded pipeline scripts symlinked into `scripts/production/`. Includes B-roll sourcing, animated captions (fade_up/typewriter/scale_in), Ken Burns motion, motion graphics (chapter transitions, lower thirds, data viz).

## File Locations
- Orchestrator: `/home/ae/AE/sleepmoney/scripts/research/orchestrator.py`
- Production scripts: `/home/ae/AE/sleepmoney/scripts/production/`
- Anti-slop v3 source: `/home/ae/AE/sleepmoney/anti-slop-upgrade/upgraded-pipeline/`
- Dashboard: `/home/ae/AE/sleepmoney/src/dashboard/index.html` (static React, no backend)

## Anti-Slop v3 Integration Status
- `patch_script_writer.py` — applied
- `patch_script_writer_broll.py` — applied (adds [BROLL:] cues)
- `patch_voice_producer.py` — applied (parses [pause:X.Xs] tags)
- Production symlinks: `shorts_assembler.py` → `shorts_assembler_v3.py`, `thumbnail_generator.py` → `thumbnail_generator_v2.py`

## Key Gaps Noted
- Voice production pipeline: marked as "NOT BUILT" in empire-architecture docs
- Growth swarm: not built
- YouTube OAuth: `youtube_auth.py` uses local HTTP server on port 8765 for redirect capture
- Long-form pipeline: motion graphics render pipeline exists but end-to-end assembly not fully tested