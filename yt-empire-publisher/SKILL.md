---
name: yt-empire-publisher
description: Upload videos to YouTube using OAuth2 resumable uploads. Includes auth setup, multi-channel support, and rate limiting.
category: productivity
---

# yt-empire-publisher Skill

## Trigger
When a finished video file (MP4) is ready to publish and has been validated by the pipeline.

## Actual Implementation (Tested)

### Credentials (Project-Level)
- **Client secrets**: `client_secrets.json` in project root (gitignored)
- **Token file**: `youtube_token.json` in project root (auto-refreshes)
- **Auth script**: `scripts/youtube_auth.py` — one-time OAuth browser flow
- **Upload script**: `scripts/youtube_upload.py` — resumable uploads with thumbnail support

### Upload Command
```bash
python3 scripts/youtube_upload.py \
  "path/to/video.mp4" \
  "Video Title" \
  "Video description with hashtags" \
  '["tag1","tag2"]' \
  public
```

### First-Time Setup for New Channel
1. Google Cloud Console → Create project → Enable YouTube Data API v3
2. Create OAuth2 credentials (Desktop app type)
3. Write `client_secrets.json` (reconstruct from client_id + client_secret if needed):
   ```json
   {
     "installed": {
       "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
       "client_secret": "YOUR_CLIENT_SECRET",
       "auth_uri": "https://accounts.google.com/o/oauth2/auth",
       "token_uri": "https://oauth2.googleapis.com/token",
       "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
       "redirect_uris": ["http://localhost"]
     }
   }
   ```
4. Run `python3 scripts/youtube_auth.py` → opens browser → authorize → saves token
5. Upload with the script

### What We Learned (Pitfalls)
- **Use `python3` not `python`** on this system
- **Channel creation CANNOT be done via API** — must be done manually in browser
- **The `installed` type** (Desktop app) is correct for `client_secrets.json`, not `web`
- **Access tokens expire after 1 hour** — upload script auto-refreshes using refresh token
- **z.ai Anthropic proxy does NOT support vision models** — need native z.ai endpoint with separate API key
- **NotebookLM MCP** uses `npx notebooklm-mcp@latest` as a stdio MCP server

### Multi-Channel Approach
Currently wired to one channel. For additional channels:
- Each needs its own Google account + YouTube channel
- Each needs separate `client_secrets.json` + token file
- Upload script can be adapted with path params per channel

---

## Reference: API Spec

### Upload Flow
1. Validate video (ffprobe, size 100MB)
2. Refresh access token via refresh_token
3. Initiate resumable upload session (POST with `uploadType=resumable`)
4. Upload binary MP4 to resumable session URI
5. Upload thumbnail (optional, 2MB, 1280x720)
6. Poll until status = "processed"

### Rate Limits
- New channel: 6 uploads / 24h, 24h cooldown
- Verified channel: 100 uploads / 24h, ~15min cooldown

### Category IDs
| Category | ID |
|---|---|
| Entertainment | 24 |
| Education | 27 |
| Science & Tech | 28 |
| Film & Animation | 1 |
| Music | 10 |
| News & Politics | 25 |
| Gaming | 20 |
| Comedy | 23 |

### Retry Policy
On API errors (5xx, network timeout), retry with exponential backoff:
- Attempt 1: immediate
- Attempt 2: wait 30 seconds
- Attempt 3: wait 2 minutes
- After 3 failures, abort and alert. Do NOT retry `failed` or `rejected` status.
