---
name: Autonomous Documentary YouTube Pipeline
description: End-to-end autonomous YouTube documentary production — research, script, voiceover, video, clips, publishing
version: 1.0.0
author: Hermes
license: MIT
tags: [youtube, autonomous, documentary, finance, video-production, pipeline]
---

# Autonomous Documentary YouTube Pipeline

## Purpose
Fully autonomous pipeline for producing long-form documentary-style YouTube videos (10-16 min) in the finance/economics systems niche. Covers topic research → documentary script generation → voiceover + visual production → cross-platform clip extraction → YouTube upload — all driven by cron with zero human involvement.

## Trigger
- Building an autonomous, profitable, sustainable YouTube channel with no human in the loop
- Producing documentary explainer content in high-CPM niches (finance, systems, economics)
- Needing a research-to-publish pipeline that runs on schedule without manual intervention

## Architecture

```
DAILY CRON (staggered):
  06:00  Research Agent      → Evaluates 5 topics from rotating pool, ranks by CPM × evergreen × competition
  07:00  Script Generator    → Deep AI research + 12-16 min documentary script (~2,400 words, 15-20 segments)
  08:00  Video Producer      → TTS voiceover (edge-tts) + visual cards (Pillow) + ffmpeg assembly
  08:30  Clip Generator      → Extracts 3 vertical 55s clips for Shorts/TikTok/Reels
  09:00  Publisher           → YouTube upload (unlisted by default) + thumbnail

HOURLY:
  Health Monitor             → Checks all pipeline stages, alerts on failure/stale output
```

## Components

| Component | File | Purpose |
|-----------|------|---------|
| Research Agent | `research_agent.py` | Rotating topic pool, AI evaluation via xAI, CPM/evergreen ranking |
| Script Generator | `script_generator.py` | Deep research + structured documentary script with timecodes |
| Video Producer | `video_producer.py` | TTS generation, visual cards, ffmpeg assembly into 1080p |
| Clip Generator | `clip_generator.py` | Vertical Short-form clip extraction with scoring |
| Thumbnail Gen | `thumbnail_generator.py` | Dark institutional aesthetic thumbnails |
| Publisher | `publisher.py` | YouTube API upload with SEO metadata (unlisted default) |
| Health Monitor | `health_monitor.py` | Pipeline watchdog with quality gates |

## Key Lessons (Learned in Production)

### 1. Config/Code Separation (CRITICAL)
**Never** use f-strings to dynamically generate another script with embedded variables. Quoting/escaping is unwinnable at 3+ nesting levels. Instead, write a **static** processing script that reads a JSON config file. The wrapper writes config JSON, then invokes the static script.

### 2. Idempotency Locks
Overlapping cron runs collide. Use a lock file to prevent duplicate processing.

### 3. Rotating Topic Pool
Maintain a persistent pool of 15-20 evergreen topics. Each run picks N from the pool using a rotation index stored on disk. Prevents duplicate topics, ensures broad coverage.

### 4. Multi-Scope Google Auth
YouTube Data API requires `youtube.upload` scope in addition to workspace scopes. Token must be re-authorized after scope changes.

### 5. Word Count Targets
Target 1,800-2,800 words for 12-16 min scripts at 150 WPM pacing. Use 15-22 segments. The script generator prompt must explicitly require this word count or AI will short-circuit at ~600 words.

### 6. PEP 668 Externally Managed Python
System Python is locked. Use the Hermes venv for pip installs: `source ~/.hermes/hermes-agent/venv/bin/activate && pip install edge-tts Pillow google-api-python-client google-auth-oauthlib`

## Script Quality Targets
- **Word count:** 1,800-2,800 words (12-16 min at 150 WPM)
- **Segments:** 15-22 timecoded sections
- **Sources:** 40%+ of segments cite a specific source
- **Tone:** Clinical precision, no filler, no YouTube clichés
- **Never say:** "in this video", "today we're going to", "let's dive in", "interestingly", "it's worth noting", "fascinating"
- **Structure:** Hook → Surface Story → Hidden Mechanism → Data/Evidence → Historical Cases → Implications → Memorable Close

## Revenue Model
- **CPM:** $18-35 for finance/economics niche
- **AdSense:** $5-10K/mo at 200-400K views/mo
- **Sponsorships:** $2-5K per integration at 50K+ subs
- **Short clips:** Discovery funnel driving long-form views
- **Back catalog:** Evergreen content compounds over years

## Dependencies
- Python 3.11+ with venv
- `edge-tts` (TTS voiceover)
- `Pillow` (visual generation)
- `ffmpeg` (video assembly)
- `google-api-python-client` + `google-auth-oauthlib` (YouTube upload)
- `requests` (xAI API calls)
- Noto/DejaVu fonts (fallback)

## Google OAuth Scopes Required
```
https://www.googleapis.com/auth/youtube.upload
https://www.googleapis.com/auth/youtube
https://www.googleapis.com/auth/youtube.readonly
https://www.googleapis.com/auth/youtube.force-ssl
```
Plus standard workspace scopes (gmail, calendar, drive, etc.).

## Cron Jobs

| Job | Schedule | Purpose |
|-----|----------|---------|
| Research Agent | `0 6 * * *` | Daily topic discovery |
| Script Generator | `0 7 * * *` | Daily script generation |
| Video Producer | `0 8 * * *` | Daily video rendering |
| Clip Generator | `0 8:30 * * *` | Daily clip extraction |
| Publisher | `0 9 * * *` | Daily YouTube upload |
| Health Monitor | `0 * * * *` | Hourly health check |