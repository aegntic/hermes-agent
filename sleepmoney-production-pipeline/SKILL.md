---
name: sleepmoney-production-pipeline
description: "Multi-channel autonomous YouTube empire pipeline for SleepMoney — research, routing, script generation, anti-slop video production, and upload across 5 channels."
tags: [youtube, youtube-shorts, long-form, multi-channel, video-production, anti-slop, faceless, automation, cron]
triggers: ["sleepmoney", "empire pipeline", "produce video", "autonomous youtube", "script writer", "video pipeline", "upload", "intake", "router", "anti-slop"]
version: 2.0.0
---

# SleepMoney Empire — Autonomous YouTube Pipeline

Full multi-channel autonomous content pipeline covering research, routing, script writing, anti-slop video production, thumbnail generation, and YouTube upload. Serves 5 channels on a zero-budget agentic architecture.

## Related Skills

- **[anti-slop-video-pipeline](anti-slop-video-pipeline)** — v3 B-roll, motion captions, Ken Burns, and motion graphics that replace generic AI-slop aesthetics. Reference for all visual quality upgrades.
- **[autonomous-youtube-pipeline](autonomous-youtube-pipeline)** — Long-form (12-16 min) documentary production pipeline (finance/systems explainer niche).
- **yt-empire-scriptwriter / yt-empire-publisher / yt-empire-voice-producer** — Specialized sub-skills for individual pipeline stages.

## Architecture Overview

```
Intake → Router → Script Writer → Voice Producer → Thumbnail Gen → Shorts/Long-form Assembler → Upload Publisher
```

### Channel Portfolio

| # | Channel | Host | Identity | Format |
|---|---------|------|----------|--------|
| 1 | **LifesABTC** | Creator (face) | Personal | Long-form + Shorts |
| 2 | **promptfail** | Faceless | Semi-personal | Shorts |
| 3 | **wwwrong** | Digital thots | Anonymous | Shorts |
| 4 | **federalReverse** | Digital thots | Anonymous | Shorts |
| 5 | **TBD** | Character | TBD | TBD |

## Directory Structure

```
/home/ae/AE/sleepmoney/
├── scripts/
│   ├── research/                    # Pipeline orchestration (cron-driven)
│   │   ├── intake_agent.py          # Stage 1: Gather research briefs
│   │   ├── router_agent.py          # Stage 2: Route briefs to channels
│   │   ├── script_writer.py         # Stage 3: Generate scripts from briefs
│   │   └── orchestrator.py          # Master cron: runs all stages sequentially
│   └── production/                  # Asset generation & assembly
│       ├── voice_producer.py        # Stage 4: TTS generation
│       ├── thumbnail_generator.py   # Stage 5: → (symlinked to anti-slop v2)
│       ├── shorts_assembler.py      # Stage 6: → (symlinked to anti-slop v3)
│       └── upload_publisher.py      # Stage 7: YouTube API upload
├── anti-slop-upgrade/               # Anti-slop v3 upgrade package
│   ├── upgraded-pipeline/
│   │   ├── shorts_assembler_v3.py   # → symlinked as shorts_assembler.py
│   │   ├── thumbnail_generator_v2.py # → symlinked as thumbnail_generator.py
│   │   ├── broll_sourcer.py         # Parse [BROLL:] cues, source images
│   │   ├── motion_captions.py       # Render animated caption PNG sequences
│   │   ├── render_motion_graphics.py # Chapter transitions, lower thirds, data viz
│   │   └── patch_*.py               # Monkey-patches for script writer + voice
│   ├── motion-graphics/             # HTML/JS templates for long-form overlays
│   └── script-personas/ANTI_SLOP_RULES.md
├── src/                             # Legacy harness (long-form pipeline)
│   ├── discovery/engine.py          # Niche discovery
│   ├── content/harvester.py         # Fact collection
│   ├── content/narrative_engine.py  # Architect + Weaver (LLM-driven)
│   ├── assets/visuals.py            # Image generation
│   ├── assets/audio.py              # TTS
│   └── assembly/editor.py           # FFmpeg assembly
├── vault/                           # Runtime data
│   ├── research/                    # raw_briefs_YYYY-MM-DD.json
│   ├── channel_queues/              # channel_queues_YYYY-MM-DD.json
│   ├── scripts/                     # Generated scripts (JSON)
│   ├── audio/                       # TTS output (future)
│   ├── video/                       # Rendered videos (future)
│   ├── thumbnails/                  # Generated thumbnails (future)
│   ├── motion_graphics/             # Pre-rendered chapter/lower-third clips
│   ├── broll/                       # B-roll manifests per channel per day
│   └── logs/                        # Pipeline logs
├── main.py                          # CLI harness: discover / content / assets / assemble
└── dashboard/index.html             # Static React dashboard (no backend)
```

## Cron Schedule (UTC)

| Time | Job | Description |
|------|-----|-------------|
| 08:00 | `intake_agent.py` | Gather daily research briefs from sources |
| 09:00 | `router_agent.py` | Route briefs to appropriate channels |
| 10:00 | `orchestrator.py` | Full pipeline: script → voice → thumbnail → assemble → upload |

## Pipeline Stages (Current)

### Stage 1: Intake Agent
- Scrape/API sources for trending content ideas
- Output: `vault/research/raw_briefs_YYYY-MM-DD.json`

### Stage 2: Router Agent
- Assign briefs to channels based on topic/audience mapping
- Output: `vault/channel_queues/channel_queues_YYYY-MM-DD.json`

### Stage 3: Script Writer
- LLM generates scripts with anti-slop rules (see anti-slop-video-pipeline)
- Includes `[BROLL:]` and `[CHART:]` cues
- Uses `[pause:X.Xs]` tags for voice rhythm
- Output: `vault/scripts/<CHANNEL>_<DATE>_<TOPIC>.json`

### Stage 4: Voice Producer
- TTS generation (piper-tts or edge-tts programmatic; Grok TTS for manual)
- Parses `[pause:X.Xs]` tags, inserts silence WAVs
- Per-channel voice config
- Output: MP3 per script

### Stage 5: Thumbnail Generator (v2)
- AI-generated base imagery + stroked typography
- Per-channel layout: cinematic (LifesABTC), terminal (promptfail), clinical (wwwrong)
- Output: JPG/PNG

### Stage 6: Shorts/Long-form Assembler (v3)
- **Shorts**: B-roll (Ken Burns) + animated captions + grain overlay + audio mix
- **Long-form**: Chapter transitions + lower thirds + timed B-roll + data viz
- Output: MP4

### Stage 7: Upload Publisher
- YouTube Data API resumable upload
- Per-channel OAuth2 tokens
- SEO metadata (title, description, tags, hashtags)

## Environment

- **Venv**: `~/.hermes/hermes-agent/venv/`
- **LLM Routing**: GLM-5.1 (scripts/planning), MiniMax (bulk work), Claude Opus (weekly analysis only, 2-3/day)
- **Dependencies**: `feedparser`, `requests`, `beautifulsoup4`, `ffmpeg` (system), `Pillow`, `edge-tts`, `piper-tts`, `playwright`
- **YouTube OAuth**: Token files at `scripts/youtube_token.json` per channel

## Production Benchmarks
- Shorts (<60s, target 55-58s): ~3 min total (script 2min, voice 15s, render 60s, encode 15s)
- Long-form (12-16 min): TBD — motion graphics render is the bottleneck

## Model Routing
- GLM-5.1: Scripts, planning, code generation, reasoning
- MiniMax 2.7 highspeed: Bulk topic generation, quick variations, speed tasks
- Claude Opus: Weekly analysis ONLY (max 2-3 prompts/day)

## Pitfalls
1. Anti-slop v3 scripts must be symlinked into `scripts/production/` (see deployment steps in anti-slop-video-pipeline skill)
2. YouTube OAuth tokens expire — `scripts/youtube_auth.py` runs local HTTP server on port 8765 for re-auth
3. Shorts must be under 60s, target 55-58s
4. Delete frame PNGs after encode (~60MB per video)
5. Use `-shortest` ffmpeg flag for audio sync
6. Pipeline logs stored in `vault/logs/pipeline_YYYY-MM-DD.log`
7. Cron jobs run from `/home/ae/AE/sleepmoney/scripts/research/`