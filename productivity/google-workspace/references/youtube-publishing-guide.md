# YouTube Publishing via google-workspace Skill

## Setup Checklist

### 1. Enable YouTube Data API v3
- Go to: https://console.cloud.google.com/apis/library/youtube.googleapis.com
- Click **Enable**

### 2. Add YouTube OAuth Scopes
Edit `scripts/setup.py` and add these scopes to the `SCOPES` list:

```python
"https://www.googleapis.com/auth/youtube.upload",
"https://www.googleapis.com/auth/youtube.readonly",
"https://www.googleapis.com/auth/youtube",
```

### 3. Re-authorize Token (if existing token was created before YouTube scopes were added)
```bash
python ~/.hermes/skills/productivity/google-workspace/scripts/setup.py --revoke
python ~/.hermes/skills/productivity/google-workspace/scripts/setup.py --auth-url --services youtube
# Complete browser flow, paste redirect URL
python ~/.hermes/skills/productivity/google-workspace/scripts/setup.py --auth-code "PASTED_URL"
python ~/.hermes/skills/productivity/google-workspace/scripts/setup.py --check
```

Expected output: `AUTHENTICATED`

### 4. Verify YouTube Access
```bash
python ~/.hermes/skills/productivity/google-workspace/scripts/google_api.py youtube channels list
```

## Channel Routing

**Problem:** The OAuth token maps to one Google account, which owns one YouTube channel. Uploading to a *different* channel requires one of:

### Option A — Link channel to same Google account
1. YouTube Studio → Settings → Channel → Account linking
2. Link target channel (e.g. @SystemicBrief)
3. API will now see both channels; the upload script's `mine=True` call returns both

### Option B — Separate Google account + separate token
1. Create a new Google account for the brand channel
2. Transfer channel ownership or create new channel under that account
3. Run full OAuth flow with that account → store as separate `google_token.json`
4. Configure the upload script to use the correct token file per channel

### Option C — Rename existing channel
1. YouTube Studio → Customization → Basic Info
2. Change channel name to target name
3. Pipeline publishes to same account — no routing fix needed

## Upload Command

The project's `publisher.py` handles the full upload flow:
- Reads video from output directory
- Loads SEO metadata from `scripts/latest_script.json`
- Uses `_upload_script.py` with separate CONFIG_PATH JSON (avoids f-string quoting issues)
- Uploads as UNLISTED by default for review before going public

## Pitfalls

- `gws` CLI is optional — not available in externally-managed Python environments. The upload uses `googleapi-python-client` directly in the project venv.
- Access tokens expire after 1 hour — the upload script auto-refreshes using the refresh token.
- New channels have a rate limit of 6 uploads/24h. Verified channels get 100 uploads/24h.
- Category 27 = Education (use for finance explainers).
- Upload as UNLISTED first, then flip to public after review.