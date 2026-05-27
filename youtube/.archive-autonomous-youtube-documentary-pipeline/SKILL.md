---
name: autonomous-youtube-documentary-pipeline
description: "Fully autonomous long-form YouTube documentary production pipeline. AI-researched, AI-scripted, AI-voiced, AI-produced finance/systems explainer videos. Runs on cron."
version: 1.0.0
author: Hermes Apollo
license: MIT
tags: [youtube, documentary, automation, long-form, finance, systems, edge-tts, ffmpeg]
---

# Autonomous YouTube Documentary Pipeline

Fully autonomous long-form (12-16 minute) documentary production for high-CPM niches (finance, economics, systems). Four-stage cron-orchestrated pipeline: Research Agent → Script Generator → Video Producer → Publisher.

## Pipeline Architecture

```
06:00 UTC  Research Agent    → rotating topic pool, AI evaluation, ranked briefs
07:00 UTC  Script Generator  → deep research + full documentary script with timestamps
08:00 UTC  Video Producer    → edge-tts voiceover + Pillow visuals + ffmpeg assembly
09:00 UTC  Publisher         → YouTube upload (unlisted) via OAuth
```

Each stage reads the previous stage's output via `latest_*.json` symlinks. Stages are independent scripts that can run standalone for testing.

## Prerequisites

- xAI API key (grok-4.20) for research evaluation and script generation
- Google Workspace OAuth with YouTube scope (see Pitfalls)
- Python venv at `~/.hermes/hermes-agent/venv/` with: `edge_tts`, `Pillow`, `requests`, `google-api-python-client`, `google-auth-oauthlib`
- `ffmpeg` and `ffprobe` on PATH
- `~/.hermes/google_token.json` and `~/.hermes/google_client_secret.json`

## Stage 1: Research Agent

**Script:** `research_agent.py`

Picks N topics from a rotating pool of 20 evergreen topics, evaluates each via xAI (grok-4.20), ranks by composite score: `CPM × evergreen_score × (1/competition_weight)`.

### Topic Pool Design
- 20-30 topics in the target niche (finance, economics, systems)
- Rotating selection ensures variety — each daily run picks the next N topics, wraps around
- Rotation index persisted in `_rotation_index.txt`

### Evaluation Output
Each topic is evaluated for:
- **CPM estimate** ($15-35 for finance niche)
- **Evergreen score** (1-10 — how relevant in 2 years?)
- **Competition level** (low/medium/high — how saturated?)
- **Production complexity** (low/medium/high — stock footage vs custom animation)
- **Search volume signal** (rising/stable/declining)

Output: dated `briefs_YYYY-MM-DD.json` + `latest_briefs.json` symlink.

### Parallel Evaluation
Uses `ThreadPoolExecutor` with `MAX_CONCURRENT=3` workers. Each topic gets its own xAI API call. Timeout 45s per call.

### Seasonal Signals
The evaluation prompt includes current-month seasonal context (e.g., "summer market patterns", "Q2 earnings prep") to bias toward timely-but-evergreen content.

## Stage 2: Script Generator

**Script:** `script_generator.py`

Takes the top-ranked brief, performs deep research, generates a full documentary script.

### Research Phase
xAI call (temperature 0.5, timeout 120s) to gather:
- Key statistics with sources
- Historical context
- Mechanism breakdown
- Counter-intuitive insights
- Real-world examples
- Expert quotes
- Future implications

### Script Generation
xAI call (temperature 0.7, timeout 180s) with strict requirements:
- Target: 12-16 minutes, 1500-2400 words, 15-22 segments
- Structure: Hook → Surface Story → What's Actually Happening → Mechanism Breakdown → Historical Evidence → Why It Matters → Closing Line
- Each segment: TIMECODE | NARRATION | VISUAL | SOURCE

### Format
```json
[
  {
    "timecode_start": "0:00",
    "timecode_end": "0:30",
    "narration": "Spoken narration text...",
    "visual": "What's on screen during this segment...",
    "source": "Data source or reference, or empty string"
  }
]
```

### Channel Voice Rules (embedded in prompt)
- NEVER: "in this video", "today we're going to", "smash that like", "let's dive in", "without further ado", "you won't believe"
- NEVER: filler like "interestingly", "it's worth noting", "what's fascinating is"
- End with a single memorable line. No CTA.
- Read aloud in your head — it must flow naturally.

### SEO Output
Separate xAI call generates:
- 5-8 search keywords
- Professional SEO description (under 160 chars, no clickbait)
- Clean thumbnail concept (dark theme, accent colors, institutional aesthetic)

Output: dated `YYYY-MM-DD_slug.json` + `latest_script.json` symlink.

## Stage 3: Video Producer

**Script:** `video_producer.py`

Three sub-stages:

### 3a: Voiceover (edge-tts)
```bash
~/.hermes/hermes-agent/venv/bin/python3 -m edge_tts \
  --voice en-US-GuyNeural --rate "+5%" \
  --text "Narration text" --write-media seg_000.mp3
```
One MP3 per segment. Each call timeout 30s.

### 3b: Visuals (Pillow / Image Generation Prompts)
Visuals can be generated two ways — use prompt-based generation for hero images and data-viz scenes, and Pillow for simple text-overlay segments:

**Prompt-based (recommended for hero visuals):**
Each segment's `visual` field is fed to an image model (Midjourney, DALL-E, Stable Diffusion). Design prompts are built from the channel's visual design spec (see `references/visual-design-spec.md`). Example prompt structure:
```
Prompt: YouTube thumbnail, 1280x720px, dark background #0D0D0D, bold white text "[TITLE]" ...
```
Save prompts to `output/<slug>/visual_prompts.json` for reproducibility.

**Pillow (for simple text/data overlays):**
Python script generates still images per segment:
- 1920×1080, dark background (#0D0D0D)
- Segment visual description rendered as text overlay
- Accent color (#00C9A7), text color (#E8E8E8), warning (#FF6B35), data (#4D9DE0)
- Title card as first frame
- Timecode and segment counter in corners

### 3c: Assembly (ffmpeg)
Each (image + audio) pair as a segment. Images looped for audio duration. Segments concatenated with crossfade.

Output: `systemic_brief_YYYYMMDD.mp4` in `output/<slug>/final/`.

### Fonts
Primary: `/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf`
Fallback: `/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf`

## Stage 5: Thumbnail Generator

**Script:** `thumbnail_generator.py`

Supports two paths:

**1. Prompt-based generation (primary):**
Reads `references/visual-design-spec.md` for prompt templates. Generates prompts from script metadata (title, thumbnail_concept) using the master template formula. Output prompts saved to `output/<slug>/visual_prompts.json` for reproducibility. Feed prompts into your image generator of choice.

**2. Pillow rendering (fallback for simple text overlays):**
Generates a professional dark-theme thumbnail from script metadata.

See `references/visual-design-spec.md` for the full design system including color tokens, typography, layout rules, and ready-to-use prompt templates for every episode type.

## Stage 4: Publisher

**Script:** `publisher.py`

Uploads rendered video to YouTube via OAuth.

### Upload Config
- Privacy: `unlisted` (user reviews before making public)
- Category: Education (27)
- Chunked resumable upload (5MB chunks)
- Snippet: title + description + tags from script metadata

### Upload Record
Saved to `upload_log.json`:
```json
[{"video_id": "...", "title": "...", "uploaded_at": "...", "url": "...", "status": "uploaded"}]
```

## Cron Orchestration

All cron jobs use `enabled_toolsets: [terminal, file]` and run sequentially:

| Job | Schedule | Command |
|-----|----------|---------|
| Research Agent | `0 6 * * *` | `cd ~/AE/01_Laboratory && XAI_API_KEY=$XAI_API_KEY python3 yt-autonomous/research_agent.py` |
| Script Generator | `0 7 * * *` | `cd ~/AE/01_Laboratory && XAI_API_KEY=$XAI_API_KEY python3 yt-autonomous/script_generator.py` |
| Video Producer | `0 8 * * *` | `cd ~/AE/01_Laboratory && python3 yt-autonomous/video_producer.py` |
| Publisher | `0 9 * * *` | `cd ~/AE/01_Laboratory && python3 yt-autonomous/publisher.py` |

### Weekly Analytics
Existing `yt-empire-analytics` skill handles performance tracking. Point it at the new channel ID once created.

## Channel Positioning

Target niche: finance/systems explainer ("how things actually work beneath the surface")
- Audience: professionals 25-45 with disposable income
- CPM: $18-35
- Revenue model: AdSense ($5-25K/mo at scale) + sponsorships ($2-5K/video) + future digital products

## Configuration Files

All in `~/AE/01_Laboratory/yt-autonomous/`:

| File | Purpose |
|------|---------|
| `channel_identity.json` | Name, handle, colors, brand guidelines, revenue model |
| `briefs/_rotation_index.txt` | Rotation state for topic pool |
| `briefs/latest_briefs.json` | Current ranked briefs for downstream consumption |
| `scripts/latest_script.json` | Current script for production |
| `output/` | Rendered videos |
| `upload_log.json` | Upload history |

## Pitfalls

1. **YouTube OAuth scope**: google-workspace token defaults don't include YouTube. Must re-authorize with `--services all,youtube` and enable YouTube Data API v3 in Cloud Console.
2. **Script too short**: xAI sometimes produces ~900 words instead of 1500+. Mitigation: explicit word count floor in prompt (`The total word count across ALL segments MUST be at least 1500 words. Count your words before outputting.`), segment count target (15-22 with `With 15 segments averaging 100 words each, that's 1500+ words`), and the all-caps directive `IMPORTANT — YOU MUST REACH THE WORD COUNT. Do not write a short script.` Do not rely on the model to estimate its own length — it consistently underestimates.
3. **SEO sensationalism**: xAI default SEO tone can be clickbaity. Mitigation: explicit prompt guardrails ("professional tone, no fear-mongering, no clickbait").
4. **ThreadPoolExecutor deadlocks**: Keep `MAX_CONCURRENT` ≤ 3 to avoid xAI rate limits. Single-threaded fallback if API key is missing.
5. **Telegram handle detection**: HTTP checks are unreliable — Telegram returns "Contact @" for all handles (taken and free). Verify manually or use Telegram Bot API.
6. **Channel creation**: The channel must exist on YouTube before the publisher can upload. Use `gapi.youtube.channels.list(mine=True)` to verify.
7. **f-string scoping in generated Python scripts**: When building Pillow render scripts or other code-gen inside a Python function, do NOT use f-strings (`f"""..."""`) that reference variables defined after the f-string. Python interpolates f-strings at definition time, not execution time. Symptom: `NameError: name 'SOME_VARIABLE' is not defined` at the generated script's runtime. Fix: use string concatenation (`"..." + f"{var}" + "..."`) and place variable definitions before their references.
8. **edge-tts is the headless TTS path**: edge-tts in the venv is reliable for unattended cron pipelines. Grok TTS requires browser automation (Chrome extension, xdotool, PulseAudio capture) and is NOT suitable for autonomous use. Always prefer edge-tts for production.
9. **OAuth token refresh failure after re-authorization**: When you revoke and re-auth with different scopes, stored scopes may not match what Google expects at refresh time. Symptom: `RefreshError: invalid_scope: Bad Request`. Fix: use `Credentials.from_authorized_user_info(token_data)` without passing scopes parameter. Use a venv to install `google-auth-oauthlib` (system Python rejects pip installs via PEP 668).
10. **Google API `channels().update()` part compatibility**: `brandingSettings` cannot be combined with `snippet` or `status` in the same `part` parameter. Split into separate API calls: one for `part=snippet`, one for `part=brandingSettings`, one for `part=status`.
11. **`search().list()` incompatible parameters**: Using both `mine=true` and `channelId=` together returns `"Incompatible parameters specified"`. Use `mine=true` alone or `channelId=` alone, never both.
12. **f-string escaping in generated upload scripts**: When building Python code with f-strings that inject values via `json.dumps()`, nested quotes can cause `SyntaxError`. Fix: separate config into a JSON file and have the generated script read it, rather than interpolating complex values into generated code.
13. **Cron job collision / rotation race**: Two cron runs or a manual + scheduled run overlapping can overwrite `latest_script.json` mid-pipeline. Symptoms: video uploaded with wrong title or short script. Mitigation: upload lock files and persistent rotation index.

## References

- `references/visual-design-spec.md` — Brand colors, typography, layout rules, and prompt templates for all visual assets
- `references/documentary-script-format.md` — TIMECODE | NARRATION | VISUAL | SOURCE format spec
- `references/research-agent-evaluation-framework.md` — CPM × evergreen × competition ranking methodology
- `references/guide-google-youtube-setup.md` — Google Cloud + YouTube API setup walkthrough

## Scripts

Scripts live at `~/AE/01_Laboratory/yt-autonomous/` (the production path used by cron jobs):

| Script | Path | Purpose |
|--------|------|---------|
| Research Agent | `~/AE/01_Laboratory/yt-autonomous/research_agent.py` | Rotating topic pool + AI evaluation + ranked briefs |
| Script Generator | `~/AE/01_Laboratory/yt-autonomous/script_generator.py` | Deep research + full documentary script |
| Video Producer | `~/AE/01_Laboratory/yt-autonomous/video_producer.py` | edge-tts + visuals (Pillow or prompt-based) + ffmpeg |
| Thumbnail Generator | `~/AE/01_Laboratory/yt-autonomous/thumbnail_generator.py` | Prompt-based or Pillow dark-theme thumbnails |
| Publisher | `~/AE/01_Laboratory/yt-autonomous/publisher.py` | YouTube OAuth upload with SEO |

**Prompt Templates:** `references/visual-design-spec.md` and `templates/thumbnail_prompt_template.md`
