# Systemic Brief Pipeline — Session Build Notes (2026-05-08)

## End-to-End Build Results

### Pipeline Stages (all tested end-to-end)
| Stage | Script | Input | Output | Status |
|-------|--------|-------|--------|--------|
| Research | `research_agent.py` | 20-topic rotating pool | `briefs/latest_briefs.json` (5 ranked topics, $26 avg CPM) | ✓ Tested |
| Script | `script_generator.py` | Top brief | `scripts/latest_script.json` (2,441 words, 18 segments, 16 min) | ✓ Tested |
| Video | `video_producer.py` | Latest script | `output/*/final/systemic_brief_*.mp4` (1920x1080 h264, 18MB) | ✓ Tested |
| Clips | `clip_generator.py` | Latest script | `clips/*/final/clip_*.mp4` (3 clips, 1080x1920, 48-58s) | ✓ Tested |
| Thumbnail | `thumbnail_generator.py` | Latest script | `thumbnails/latest_thumbnail.png` (1280x720) | ✓ Tested |
| Upload | `publisher.py` → `_upload_script.py` | Video + metadata | YouTube video (UNLISTED) | ✓ Live |
| Health | `health_monitor.py` | All outputs | Console report | ✓ Tested |

### Cron Jobs (6 total, all active)
```
06:00  Research Agent    (job_id: 762adfae9b17)  last_ok: 06:01
07:00  Script Generator  (job_id: 69f9c9f0dd46)  last_ok: 07:03
08:00  Video Producer    (job_id: 1703201317b9)  last_ok: 08:01
08:30  Clip Generator    (inline in video producer)
09:00  Publisher         (job_id: 9e4a156dd5e9)  last_ok: 09:01
Hourly Health Monitor    (job_id: 5ba7e104ca1d)  last_ok: 10:00
```

### Live Video
- YouTube ID: `StU1o3tzk2E`
- Title: "The Hidden Trigger That Crashes Markets"
- URL: https://youtube.com/watch?v=StU1o3tzk2E
- Status: UNLISTED
- Channel: @SystemicBrief (on prompt FaiL account until rename)

### First Run Bugs Fixed
1. **Script too short** — AI wasn't hitting word count. Fixed: added explicit segment count targets (15-22 segments) and word count floors (1800+) in the prompt template.
2. **f-string quoting in generated upload script** — `{{title}}` in f-string produced valid literal, but subsequent JSON values caused `NameError`. Fixed: separated config JSON from upload script.
3. **Python import ordering** — `from datetime import datetime` was inside `main()` but used earlier. Fixed: moved to top-level import with `timezone`.
4. **PEP 668 in system Python** — `setup.py` called system python3 which is externally managed. Fixed: explicitly use venv python3 at `~/.hermes/hermes-agent/venv/bin/python3`.
5. **Cron collision** — two script-generator runs overwrote each other. Fixed: added lock file in publisher.
6. **YouTube scope missing** — `google_token.json` lacked YouTube scopes. Fixed: patched `scripts/setup.py` SCOPES list, revoked and re-authorized.

### Revenue Model Targets
- AdSense: $18-30 RPM → $5-10K/mo at 200-400K views/mo
- Sponsorships: $2-5K/integration at 50K+ subs
- Cross-promotion: Shorts → long-form → subscriber growth
- Future: "Systems Library" digital products

### Key Metrics (First Topic Evaluated)
- Topic: "The Hidden Trigger That Crashes Markets"
- Estimated CPM: $28
- Evergreen Score: 9/10
- Competition: Medium
- Production Complexity: High
- Word Count: 2,441 words
- Duration: ~16 minutes
- Sources Cited: 12