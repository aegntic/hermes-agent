---
name: autonomous-youtube-pipeline
description: Fully autonomous long-form YouTube documentary production pipeline — research, script generation, video production, publishing. Finance/systems explainer niche targeting high CPM ($18-35 RPM).
version: 1.0.0
triggers:
  - "autonomous youtube channel"
  - "fully autonomous youtube"
  - "systemic brief"
  - "documentary pipeline"
  - "finance explainer channel"
  - "high cpm youtube automation"
  - "youtube production pipeline long form"
---

# Autonomous YouTube Pipeline

Fully autonomous long-form YouTube documentary production. Research → Script → Produce → Publish, all on cron.

## Niche & Economics

- **Niche**: Financial/economic systems explainer (hidden mechanics, institutional behavior, market structure)
- **CPM**: $18-35 RPM (finance-adjacent content)
- **Breakeven at 200K views/mo**: $5-10K from AdSense alone
- **Additional revenue**: Sponsorships ($2-5K/integration at 50K+ subs), affiliate, digital products
- **Competitive advantage**: Zero marginal cost per video via AI autonomy

## Architecture

```
Daily cron pipeline:
06:00 UTC — Research Agent        → 5 topics from rotating pool, evaluated by xAI, ranked by CPM×evergreen×competition
07:00 UTC — Script Generator      → Deep research + full documentary script (12-16 min, ~2400 words)
08:00 UTC — Video Producer        → Edge-TTS voiceover + Pillow visuals + ffmpeg assembly (1920x1080 h264)
09:00 UTC — Publisher             → YouTube upload (unlisted) + thumbnail + SEO metadata
```

All stages consume the output of the previous stage via `latest_*` JSON files.

### Pipeline Architecture (Detailed)

Four-stage cron-orchestrated pipeline with symlink-based handoff:

```
06:00 UTC  Research Agent    → rotating topic pool, AI evaluation, ranked briefs
07:00 UTC  Script Generator  → deep research + full documentary script with timestamps
08:00 UTC  Video Producer    → edge-tts voiceover + Pillow visuals + ffmpeg assembly
09:00 UTC  Publisher         → YouTube upload (unlisted) via OAuth
```

Each stage reads the previous stage's output via `latest_*.json` symlinks. Stages are independent scripts that can run standalone for testing.

### Cron Orchestration

All cron jobs use `enabled_toolsets: [terminal, file]` and run sequentially:

| Job | Schedule | Command |
|-----|----------|---------|
| Research Agent | `0 6 * * *` | `cd ~/AE/01_Laboratory && XAI_API_KEY=$XAI_API_KEY python3 yt-autonomous/research_agent.py` |
| Script Generator | `0 7 * * *` | `cd ~/AE/01_Laboratory && XAI_API_KEY=$XAI_API_KEY python3 yt-autonomous/script_generator.py` |
| Video Producer | `0 8 * * *` | `cd ~/AE/01_Laboratory && python3 yt-autonomous/video_producer.py` |
| Publisher | `0 9 * * *` | `cd ~/AE/01_Laboratory && python3 yt-autonomous/publisher.py` |

### Configuration Files

All in `~/AE/01_Laboratory/yt-autonomous/`:

| File | Purpose |
|------|---------|
| `channel_identity.json` | Name, handle, colors, brand guidelines, revenue model |
| `briefs/_rotation_index.txt` | Rotation state for topic pool |
| `briefs/latest_briefs.json` | Current ranked briefs for downstream consumption |
| `scripts/latest_script.json` | Current script for production |
| `output/` | Rendered videos |
| `upload_log.json` | Upload history |

## Scripts

### Research Agent
`scripts/research_agent.py` — Evaluates topics from a rotating pool of 20 evergreen topics. Uses xAI (grok-4.20) to produce structured briefs with CPM estimates, evergreen scores, competition levels, hooks, and outlines. Outputs to `briefs/latest_briefs.json`. Rotation state tracked via `briefs/_rotation_index.txt`.

**Topic Pool Design:** 20-30 topics in the target niche, rotating selection ensures variety — each daily run picks the next N topics, wraps around. Rotation index persisted in `_rotation_index.txt`.

**Parallel Evaluation:** Uses `ThreadPoolExecutor` with `MAX_CONCURRENT=3` workers. Each topic gets its own xAI API call. Timeout 45s per call.

**Evaluation Output:** Each topic is evaluated for CPM estimate ($15-35 for finance niche), evergreen score (1-10), competition level (low/medium/high), production complexity (low/medium/high), and search volume signal (rising/stable/declining). Seasonal context injected into the evaluation prompt.

### Script Generator
`scripts/script_generator.py` — Takes the top-ranked brief, performs deep research (xAI), generates a full documentary script. Outputs timecoded segments (TIMECODE | NARRATION | VISUAL | SOURCE) plus SEO metadata.

**Research Phase:** xAI call (temperature 0.5, timeout 120s) to gather key statistics with sources, historical context, mechanism breakdown, counter-intuitive insights, real-world examples, expert quotes, and future implications.

**Script Generation:** xAI call (temperature 0.7, timeout 180s) targeting 12-16 minutes, 1500-2400 words, 15-22 segments. Structure: Hook → Surface Story → What's Actually Happening → Mechanism Breakdown → Historical Evidence → Why It Matters → Closing Line.

**Channel Voice Rules (embedded in prompt):**
- NEVER: "in this video", "today we're going to", "smash that like", "let's dive in", "without further ado", "you won't believe"
- NEVER: filler like "interestingly", "it's worth noting", "what's fascinating is"
- End with a single memorable line. No CTA.
- Read aloud in your head — it must flow naturally.

**SEO Output:** Separate xAI call generates 5-8 search keywords, professional SEO description (under 160 chars, no clickbait), and clean thumbnail concept.

### Video Producer
`scripts/video_producer.py` — Three sub-stages:

**3a: Voiceover (edge-tts):** `en-US-GuyNeural` at +5% rate. One MP3 per segment. Each call timeout 30s.

**3b: Visuals (Pillow / Image Generation Prompts):** Prompt-based generation for hero images and data-viz scenes; Pillow for simple text-overlay segments. Design prompts built from `references/visual-design-spec.md`.

**3c: Assembly (ffmpeg):** Each (image + audio) pair as a segment. Images looped for audio duration. Segments concatenated with crossfade.

**Fonts:** Primary: `/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf`, Fallback: `/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf`

### Thumbnail Generator
`scripts/thumbnail_generator.py` — Creates YouTube thumbnails in the Systemic Brief brand style (dark background, accent bars, data grid pattern, clean typography). Supports both prompt-based generation (primary) and Pillow rendering (fallback for simple text overlays). See `references/visual-design-spec.md` for the full design system.

### Publisher
`scripts/publisher.py` — Uploads to YouTube via OAuth (requires youtube.upload scope). Uploads as UNLISTED by default for human review before going public.

**Upload Config:** Privacy: `unlisted`, Category: Education (27), Chunked resumable upload (5MB chunks). Snippet: title + description + tags from script metadata.

**Upload Record:** Saved to `upload_log.json`.

## Channel Identity

- **Name**: Systemic Brief
- **Handle**: @SystemicBrief
- **Tagline**: "How systems actually work"
- **Tone**: Clinical precision with narrative momentum. Not sensational, not academic.
- **Audience**: Professionals 25-45 with disposable income
- **Visual**: Dark theme (#0D0D0D BG), teal accent (#00C9A7), institutional aesthetic
- **Format**: 12-16 minute documentary explainers, 2 videos/week
- **Never**: YouTube clichés, fear-mongering, "smash that like", "in this video we'll"

## Pitfalls

### Script Generation
- **AI produces shorter scripts than requested** — must specify explicit word count minimums AND segment count targets. Without both, scripts come out 40-60% of target length. Include: "The total word count across ALL segments MUST be at least X words. Count your words before outputting."
- **SEO descriptions become clickbait** — when using AI for SEO metadata, explicitly constrain against fear-mongering and clickbait. Include: "Professional, accurate description — no clickbait, no fear-mongering, just what the video actually explains."
- **Thumbnail concepts become sensational** — same issue. Constrain: "Clean, professional visual concept — data-driven, institutional aesthetic. No sensational imagery."

### Video Production
- **f-string scoping in Pillow scripts** — when generating Python scripts as strings that use f-string interpolation, variables must be defined before the f-string, not after. Prefer explicit string concatenation over large f-string blocks for generated scripts.
- **Long-form frame rendering is impractical** — don't render every frame (16 min × 30fps = 28,800 frames). Instead: render one still image per segment, loop for audio duration, crossfade between segments with ffmpeg.
- **Edge-TTS is the programmatic TTS** — Grok TTS requires browser automation (WIP, see grok-voiceover skill). Use edge-tts for fully autonomous production.

### Publishing
- **f-string scoping in generated scripts** — when dynamically generating Python upload scripts via f-strings, `{{title}}` becomes literal `{title}` in the output, but if that string contains JSON values with double quotes, the result is a syntax error or `NameError`. Fix: write all runtime values to a JSON config file, then have the upload script read that config. Keep generated code minimal and data-driven.

### Publishing

- **f-string scoping in generated scripts** — when dynamically generating Python upload scripts via f-strings, `{{title}}` becomes literal `{title}` in the output, but if that string contains JSON values with double quotes, the result is a syntax error or `NameError`. Fix: write all runtime values to a JSON config file, then have the upload script read that config. Keep generated code minimal and data-driven.

- **Upload script quoting errors** — `json.dumps(title)` inside an f-string that also uses double quotes produces broken Python. Use single-quoted f-strings (`f'...{json.dumps(title)}...'`) or, better, separate config from code entirely. The project's `_upload_script.py` pattern (static script + injected CONFIG_PATH JSON) handles this correctly.

- **Cron overlap causing script/rotation race conditions** — multiple script-generator cron runs can overwrite each other's output. Each stage should check for a lock file before proceeding, and the rotation index should advance atomically at the start of each research run.

- **YouTube OAuth scope is separate from Google Workspace** — the google-workspace skill's `setup.py` must be patched to include `youtube.upload`, `youtube.readonly`, and `youtube` scopes. Existing tokens must be revoked (`--revoke`) and re-authorized. The YouTube Data API v3 must also be enabled in Google Cloud Console.

- **Channel routing: OAuth token maps to one Google account / one YouTube channel** — an OAuth token created for `account-A@gmail.com` will only upload to the YouTube channel owned by that account. Uploading to a *different* channel (e.g. @SystemicBrief on a different Google account) requires one of:
  1. **Link the target channel** — YouTube Studio → Settings → Channel → Account linking, linking @SystemicBrief to the same Google account.
  2. **Rename the existing channel** — if the OAuth account's channel can be rebranded to the target name.
  3. **Separate OAuth token** — create a new Google account for the target channel, run the OAuth flow again, maintain separate `google_token.json` files.
  This is critical for identity firewall setups where personal and brand channels must stay separated.

- **Brand Account channels block API routing via `channelId`** — if the target channel (@SystemicBrief) is a Brand Account and is *not* the OAuth account's default channel, passing `"channelId": "UCxxxx"` in the snippet body **does not work**. The YouTube Data API's `channels().list(mine=true)` returns only the personal default channel. Brand Account uploads require the [Content Owner API](https://developers.google.com/youtube/v3/guides/authentication#owned_channels) with YouTube CMS access (Partner Program enrollment). Without CMS access, the only options are: (a) make the target channel your default, (b) rename/rebrand your default channel, or (c) use browser automation (Playwright) to drive YouTube Studio uploads directly.

- **`publisher.py` `find_latest_video()` picks wrong file when subdirectories share upload dates** — `os.walk` + `sorted(files)` sorted alphabetically by filename, not by full path or modification time. If two subdirectories both contain `systemic_brief_20260508.mp4`, the wrong one may be selected. Fix: sort by `os.path.getmtime()` or `os.path.getctime()` on the full path, or select from the most recently modified subdirectory first.

- **`gws` CLI may not be available** — in externally-managed Python environments (Debian/Ubuntu system Python), `pip install google-workspace-cli` will fail. The upload still works via direct `googleapiclient` usage in the project venv; `gws` is optional.

### Visual Identity Pipeline

The full pipeline now includes brand asset generation alongside video production:

| Asset | Spec | Purpose |
|-------|------|---------|
| Profile picture | 800×800px, teal #00C9A7 on #0D0D0D | YouTube channel avatar |
| Banner | 2560×1440px, institutional dark | YouTube channel banner |
| Video watermark | 200×50px, transparent | Corner overlay on all videos |
| Thumbnail template | 1280×720px, split layout | Background for per-episode thumbnails |

Design tokens: BG `#0D0D0D`, Primary accent `#00C9A7`, Alert accent `#FF6B35`, Text `#E8E8E8`. Font: Noto Sans. Assets are generated via prompt-based image generation + Pillow fallback. See `references/visual-design-spec.md`.

### End-to-End Test Results

First video successfully uploaded via the pipeline:
- **Title:** The Hidden Trigger That Crashes Markets
- **VIDEO_ID:** `G3ahxTlDpLc`
- **Resolution:** 1920×1080, h264/AAC, 17.4 MB, ~16 min
- **Note:** Uploaded to OAuth account's default channel (not the target @SystemicBrief) — channel routing must be resolved before production use.

### Dependencies

```bash
# In hermes-agent venv:
pip install edge-tts Pillow google-api-python-client google-auth-oauthlib
# System:
apt install ffmpeg fonts-noto
```

`gws` CLI is **optional** — the upload pipeline uses `googleapiclient` directly.

## References

- `references/channel-identity-template.md` — Brand colors, typography, layout rules, and prompt templates for all visual assets
- `references/channel-identity.json` — Full brand specification (name, handle, tagline, revenue targets, color tokens)
- `references/documentary-script-format.md` — TIMECODE | NARRATION | VISUAL | SOURCE format spec with session learnings
- `references/guide-google-youtube-setup.md` — Google Cloud + YouTube API setup walkthrough
- `references/research-agent-evaluation-framework.md` — CPM × evergreen × competition ranking methodology
- `references/script-format.md` — Script JSON schema, quality requirements, and AI generation pitfalls
- `references/systemic-brief-pipeline-session.md` — End-to-end build results, cron jobs, first-run bugs fixed, revenue targets
- `references/visual-design-spec.md` — Full design system including color tokens, typography, layout rules, and prompt templates

## Related Skills

- **sleepmoney-production-pipeline** — Short-form (<60s) YouTube Shorts pipeline for personal finance. This skill covers long-form (12-16 min) documentary production.
- **grok-voiceover** — Grok TTS via browser automation (WIP). This skill uses edge-tts as the production TTS; Grok TTS can be substituted when browser automation is complete.
- **google-workspace** — Provides the OAuth foundation for YouTube uploads. Must have YouTube scopes added (see Pitfalls).
- **polymarket-stealth-hunter** — Separate domain (on-chain trading), listed for cross-reference only.
