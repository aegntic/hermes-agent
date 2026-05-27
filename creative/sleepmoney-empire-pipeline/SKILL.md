---
name: sleepmoney-empire-pipeline
description: Multi-channel autonomous YouTube empire pipeline. 5 channels, two-cluster research, persona-based script cracking, FFmpeg shorts assembly, Pillow thumbnails, and full cron automation. Zero-budget growth via agent swarms.
tags: [youtube, multi-channel, automation, agent-swarm, content-pipeline, faceless]
triggers: ["youtube empire", "multi-channel pipeline", "sleepmoney empire", "autonomous content"]
version: 2.0.0
author: Hermes Agent
---

# SleepMoney Empire Pipeline

Multi-channel autonomous YouTube network. 5 channels, zero budget, full agentic pipeline.

## Channel Architecture

| # | Handle | Tone | Identity | Voice | Upload Account |
|---|---|---|---|---|---|
| 1 | @lifesabtc | Raw survivor | Personal | Your voice / clone | aegntic.limited@gmail.com |
| 2 | @promptfail | Snarky intellectual | Faceless | AI voice | aegntic@gmail.com |
| 3 | @wwwrong | Absurdist deadpan | Anonymous | Digital thot | TBD |
| 4 | @federalreverse | Serious militant | Anonymous | AI voice | TBD |
| 5 | @tartariantherapist | Cinematic clinical | Faceless | Documentary narrator | TBD |

## Pipeline Architecture

```
Intake Agent -> Router Agent -> Script Writer -> Voice Producer -> Thumbnail Gen -> Shorts Assembler -> Upload Publisher
```

All stages run via orchestrator.py scheduled by cron at 10:00 UTC daily.

## Directory Structure

```
/home/ae/AE/sleepmoney/
├── scripts/
│   ├── research/
│   │   ├── intake_agent.py       # Scrape RSS + web sources
│   │   ├── router_agent.py       # Score briefs for channel fit
│   │   ├── script_writer.py      # LLM persona cracking
│   │   └── orchestrator.py       # Master pipeline runner
│   └── production/
│       ├── voice_producer.py     # TTS per channel
│       ├── thumbnail_generator.py # Pillow 1280x720 thumbs
│       ├── shorts_assembler.py   # FFmpeg 9:16 with SRT captions
│       └── upload_publisher.py   # YouTube API wrapper
├── vault/
│   ├── research/                  # raw_briefs_YYYY-MM-DD.json
│   ├── channel_queues/            # channel_queues_YYYY-MM-DD.json
│   ├── scripts/                   # Generated script JSONs
│   ├── audio/                     # TTS MP3 output
│   ├── video/                     # Rendered MP4s
│   ├── thumbnails/                # 1280x720 JPGs
│   └── logs/                      # Pipeline logs
└── empire-architecture/           # Spec docs
```

## Two-Cluster Research

**Cluster 1 (Clean Feed):** Crypto, AI, privacy, regulation, ancient mysteries
- RSS: The Block, Messari, arXiv cs.AI
- Web search: DuckDuckGo HTML scraping (no API key)
- GitHub trending, Hugging Face

**Cluster 2 (Adult Feed):** wwwrong only
- sickipedia.com scraper
- Reddit WSB, crypto memes
- 4chan /biz/ threads

## Router Scoring

Each brief scored per channel using keyword affinity + cluster alignment. Top brief per channel routed daily.

## Script Personas

Per-channel system prompts stored in script_writer.py:
- **LifesABTC**: Raw survivor voice, "whatever doesnt kill you can fuck you up mentally"
- **promptfail**: Unhinged AI researcher + crypto alpha hunter
- **wwwrong**: Digital thot PhD in Internet Degeneracy, deadpan clinical
- **federalReverse**: Privacy militant, operational language
- **TartarianTherapist**: "Your symptoms match the collapse of [ancient civilization]"

## Voice Config

**PRIMARY: Piper local TTS** (zero API cost, works offline)

| Channel | Model | Speed | Character |
|---|---|---|---|
| LifesABTC | en_US-ryan-high | 1.0x | Warm male |
| promptfail | en_US-joe-medium | 1.15x | Snarky male |
| wwwrong | en_US-amy-medium | 1.0x | Deadpan female |
| federalReverse | en_GB-alan-medium | 0.95x | Authoritative British |
| TartarianTherapist | en_US-lessac-medium | 0.9x | Documentary narrator |

Download URL: `https://huggingface.co/rhasspy/piper-voices/resolve/main/en/{lang}/{speaker}/{quality}/`

**API TTS pitfalls discovered:**
- xAI TTS returns 403 "Team is not authorized" — do not rely on this
- OpenAI TTS returns 401 even with valid keys — key may be scoped for chat only
- Piper `synthesize_wav(text, wav_file)` is the correct method (not `synthesize`)
- Speed adjustment via ffmpeg `-af atempo={speed}` after WAV generation
- Install: `pip install piper-tts` (includes onnxruntime)

**Legacy API config (do not use as primary):**
| Channel | Provider | Voice | Speed |
|---|---|---|---|
| LifesABTC | OpenAI | alloy | 1.0x |
| promptfail | OpenAI | echo | 1.1x |
| wwwrong | OpenAI | nova | 1.0x |
| federalReverse | OpenAI | onyx | 0.95x |
| TartarianTherapist | OpenAI | fable | 0.9x |

## Thumbnail Styles

Pillow-based, zero API cost. Per-channel colors:
- LifesABTC: Orange/black
- promptfail: Green/black (glitch)
- wwwrong: Pink/purple (vaporwave)
- federalReverse: Red/black (military)
- TartarianTherapist: Gold/dark blue (cinematic)

## Shorts Assembly

FFmpeg 1080x1920, 30fps, H.264:
```bash
ffmpeg -y -f lavfi -i color=c=BG:s=1080x1920:r=30:d=DURATION \
  -i audio.mp3 \
  -vf "subtitles=captions.srt:force_style='FontSize=48,...'" \
  -c:v libx264 -preset fast -crf 28 -c:a aac -b:a 128k -shortest \
  output.mp4
```

SRT captions generated from script text, auto-split by sentence.

## Cron Schedule

```
0 10 * * * cd /home/ae/AE/sleepmoney/scripts/research && \
  source ~/.hermes/hermes-agent/venv/bin/activate && \
  python3 orchestrator.py >> /home/ae/AE/sleepmoney/vault/logs/cron.log 2>&1
```

## Required Packages

Inside the hermes-agent venv:
- feedparser (RSS parsing)
- requests + beautifulsoup4 (web scraping)
- Pillow (thumbnail generation)
- ffmpeg (system package for video encoding)

## API Configuration

Script generation uses xAI chat completions endpoint.
TTS uses OpenAI audio/speech endpoint with fallback to xAI.
Upload requires YouTube OAuth tokens per channel.

## Pitfalls Learned

1. **Piper TTS is the reliable path.** xAI TTS 403s, OpenAI TTS 401s even with valid keys. Local Piper is zero-cost and offline-capable.
2. **Piper API:** Use `synthesize_wav(text, wav_file)` not `synthesize()`. Download from `huggingface.co/rhasspy/piper-voices/resolve/main/en/...`
3. **FFmpeg captions:** The `subtitles` filter with SRT files is more reliable than `drawtext` which requires explicit font paths. Generate SRT from script text, then burn in.
4. **DuckDuckGo HTML scraping fails.** `html.duckduckgo.com/html/?q=` returns 202 with zero results. Use Reddit JSON API (`reddit.com/r/{sub}/hot.json`) and RSS feeds instead.
5. **RSS feeds are unreliable.** The Block works; Messari often returns empty. Always have multiple sources per cluster.
6. **Script writer DATE_STR must be set inside run_batch() as a global.** Module-level default causes name errors when called from orchestrator.
7. **Use separate audio directories per channel** to prevent filename collisions and enable per-channel voice config.
8. **Upload videos as private first** for human approval gate. Never auto-publish.
9. **YouTube bot detection** cares more about erratic behavior than multiple channels from one IP. Consistent home IP is acceptable.
10. **xAI chat API works** (`/v1/chat/completions`) but do not confuse with TTS endpoint. Script generation via xAI chat is fine; TTS is not.

## Identity Firewall

- Separate Google accounts per channel
- Separate Chrome profiles for uploads
- Different AI voice models per anonymous channel
- No cross-linking between channels
- Easter egg references only after 30-day baseline

## Growth Swarm (Built)

All agents run via `growth_orchestrator.py` every 4 hours.

| # | Agent | File | Status | Description |
|---|---|---|---|---|
| 1 | Trend-Hijack | `scripts/growth/trend_hijack.py` | WORKING | Monitors Reddit + RSS for viral moments matching channel keywords. Detects triggers when ≥3 keyword matches found. Generates response script outlines. |
| 2 | Metadata-Optimize | `scripts/growth/metadata_optimize.py` | WORKING | Generates 5 title variants per video, scores with predicted CTR model (length, power words, urgency, questions, numbers). Selects winner. Tracks variants in JSON. |
| 3 | Comment-Seed | `scripts/growth/comment_seed.py` | WORKING | Searches trending videos per niche, generates value-add comments (not spam) with subtle channel branding. Max 5 comments/channel/day. Status: "generated" until browser automation wired. |
| 4 | Reddit-Distribute | — | PLANNED | Companion thread posts to relevant subreddits |
| 5 | Cross-Platform Clip | — | PLANNED | Repurpose Shorts hooks for X/FB/IG/Telegram |
| 6 | SEO Blog Agent | — | PLANNED | NotebookLM deep-dive to blog posts for correlating sites |
| 7 | Analytics-Feedback | — | PLANNED | Ingest YT Analytics, adjust timing/topics |

### Trend-Hijack Agent Details

Sources per channel:
- **LifesABTC**: r/Bitcoin, r/CryptoCurrency, The Block RSS
- **promptfail**: r/LocalLLaMA, r/MachineLearning, arXiv cs.AI RSS
- **wwwrong**: r/wallstreetbets, r/cryptocurrencymemes, r/copypasta
- **federalReverse**: r/privacy, r/technology, Ars Technica RSS
- **TartarianTherapist**: r/AlternativeHistory, r/HighStrangeness

Uses Reddit JSON API (`reddit.com/r/{sub}/hot.json`) and feedparser for RSS. No API keys required.

### Metadata-Optimize Scoring Weights

```python
CTR_FEATURES = {
    "title_length_chars": {"optimal": (40, 70), "weight": 0.15},
    "has_number": {"weight": 0.12},
    "has_question": {"weight": 0.10},
    "has_urgency_word": {"weight": 0.15},
    "has_brackets": {"weight": 0.08},
    "has_power_word": {"weight": 0.18},
    "has_emoji": {"weight": 0.05},
    "all_caps_word": {"weight": 0.10},
    "starts_with_how_why_what": {"weight": 0.07},
}
```

## Content Velocity

| Format | Per Channel | Network Total |
|---|---|---|
| Long-form | 1/week | 5/week |
| Shorts | 4-6/week | 20-30/week |
| **Total** | **5-7** | **25-35/week** |

## Next Steps to Complete

1. ~~Fix TTS API~~ → **DONE:** Piper local TTS working
2. ~~Build growth swarm~~ → **PARTIALLY DONE:** Trend-hijack, metadata-optimize, comment-seed built. Reddit, cross-platform, SEO blog, analytics still planned.
3. Create 3 remaining Google accounts + OAuth tokens for upload
4. Add long-form video pipeline (Remotion or advanced FFmpeg with B-roll)
5. Wire browser automation for automatic comment posting
6. Implement analytics-feedback loop
