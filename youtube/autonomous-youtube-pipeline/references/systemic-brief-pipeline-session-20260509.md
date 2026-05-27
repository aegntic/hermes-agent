# Systemic Brief Pipeline — Session Notes (2026-05-09)

## Context
Full build-out of autonomous YouTube documentary pipeline for @SystemicBrief channel. Visual assets, channel launch package, and end-to-end pipeline tested and verified.

## Key Findings & Learnings

### 1. Brand Account API Routing Limitation
- **Problem:** OAuth token for `aegntic@gmail.com` maps to `@promptfail` (UC16AZwujVmrVea2ornTyeIw). @SystemicBrief (UCln2iZU3sRnpfnClVJiWl1A) is a Brand Account channel under the same Google account but NOT the default channel.
- **API behavior:** `channels().list(mine=true)` only returns the personal default channel, not Brand Account channels.
- **Attempted fix:** Adding `"channelId": "UCln2iZU3sRnpfnClVJiWl1A"` to the snippet body in the upload request — **does not work**. The API ignores this field or rejects it silently.
- **Verified workaround:** No programmatic solution without Content Owner API (requires YouTube CMS access / Partner Program enrollment).
- **Resolution paths:**
  - (A) Rename @promptfail → "Systemic Brief" and rebrand (fastest, merges channels)
  - (B) Make @SystemicBrief the default channel in YouTube Studio (if UI allows)
  - (C) Use browser automation (Playwright) to drive YouTube Studio uploads directly
  - (D) Create separate Google account, run new OAuth, maintain two tokens

### 2. `publisher.py` File Selection Bug
- **Problem:** `find_latest_video()` uses `os.walk()` + `sorted(files)` which sorts alphabetically by filename only. When two subdirectories contain `systemic_brief_20260508.mp4` (same name, different renditions), the wrong file may be selected.
- **Fix:** Sort by `os.path.getmtime()` descending to always pick the most recently modified video:
  ```python
  candidates = []
  for root, dirs, files in os.walk(OUTPUT_DIR):
      for f in files:
          if f.endswith(".mp4") and f.startswith("systemic_brief"):
              full = os.path.join(root, f)
              candidates.append((os.path.getmtime(full), full))
  candidates.sort(reverse=True)
  return candidates[0][1] if candidates else None
  ```

### 3. Google Workspace OAuth Token Scopes
- **Verified:** Token at `~/.hermes/google_token.json` has all required YouTube scopes:
  - `youtube.upload` ✅
  - `youtube.readonly` ✅
  - `youtube` ✅
- The `setup.py` SCOPES list already includes these (added 2026-05-08). No code changes needed.
- Token auto-refreshes via `google.auth.transport.requests.Request`.

### 4. Upload Script Architecture (Working)
- The static `_upload_script.py` + injected `CONFIG_PATH` JSON pattern works correctly.
- Avoids f-string scoping bugs from previous versions.
- Uses `googleapiclient` directly (not `gws` CLI) — `gws` is optional.
- `googleapiclient` is installed in the venv at `~/.hermes/hermes-agent/venv/bin/python3`.

### 5. End-to-End Test Results
- Test upload 1 (to @promptfail): VIDEO_ID `G3ahxTlDpLc` — private
- Test upload 2 (to @promptfail, with channelId param): VIDEO_ID `b_BOOZK2hNY` — private
- Both confirmed: channelId parameter does NOT override routing for Brand Account targets
- Video specs: 1920×1080, h264/AAC, ~16 min, 17.4 MB

### 6. Visual Assets Delivered
All stored in `~/AE/01_Laboratory/yt-autonomous/thumbnails/`:

| Asset | File | Spec |
|-------|------|------|
| Profile | `profile_800x800.png` | 800×800, teal network-node "S" |
| Banner | `banner_2560x1440.png` | 2560×1440, dark institutional |
| Watermark | `watermark_200x50.png` | 200×50, transparent "SB" |
| Template | `thumbnail_template_1280x720.png` | 1280×720, reusable |

### 7. Channel Copy Ready
- Description, keywords, first-episode metadata all in `CHANNEL_LAUNCH.md`
- First video title: "The Hidden Trigger That Crashes Markets"
- 12 cited sources, SEO tags, full description template

## Pending Actions
- [ ] User must choose channel routing solution (Option A/B/C/D above)
- [ ] First video needs to go public/unlisted on @SystemicBrief
- [ ] Wire automated cron jobs once upload routing is resolved

## Decision Log
- User confirmed `aegntic@gmail.com` is Owner of @SystemicBrief Brand Account
- User has direct YouTube Studio access to @SystemicBrief
- Manual upload recommended as immediate path; automation blocked by Brand Account API limitation