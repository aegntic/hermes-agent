# Google Workspace + YouTube Setup — Autonomous YouTube Pipeline

## Initial Setup (One-Time)

### 1. Create Google Cloud OAuth client
1. Go to https://console.cloud.google.com/projectselector2/home/dashboard
2. Enable APIs: Gmail, Calendar, Drive, Sheets, Docs, **YouTube Data API v3**
3. Create OAuth 2.0 Client ID → Application type: Desktop app
4. Download JSON → save as `~/.hermes/google_client_secret.json`

### 2. First Authentication (aegntic@gmail.com)
```bash
# Run setup — will print an auth URL
python3 ~/.hermes/skills/productivity/google-workspace/scripts/setup.py --auth-url --services all,youtube

# Open URL in browser, authorize, paste redirect URL back
# Token saved to ~/.hermes/google_token.json
```

### 3. Verify YouTube Access
```bash
source ~/.hermes/hermes-agent/venv/bin/activate
python3 -c "
import json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

with open('/home/ae/.hermes/google_token.json') as f:
    t = json.load(f)
creds = Credentials.from_authorized_user_info(t)
yt = build('youtube', 'v3', credentials=creds)
resp = yt.channels().list(part='snippet', mine=True).execute()
for c in resp['items']:
    print(f\"{c['id']}: {c['snippet']['title']}\")
"
```

## Channel Branding (API)

> ⚠️ **Pitfall**: `brandingSettings` cannot be combined with `snippet` or `status`
> in the same `channels().update()` call. Split into separate calls.

```python
# Snippet (title, description, keywords)
youtube.channels().update(part="snippet", body={...}).execute()

# Branding (keywords, showBrowseView)  
youtube.channels().update(part="brandingSettings", body={...}).execute()

# Status (privacy)
youtube.channels().update(part="status", body={...}).execute()
```

## Linking a Different Google Account's Channel

If your OAuth client (client_id: `181143848424-...`) is registered under
`aegntic@gmail.com` at Google Cloud Console, the OAuth flow will always return
that account's credentials even if you sign in with a different email.

**Options:**
- A: Link the target channel to `aegntic@gmail.com` via YouTube Studio → Settings → Channel → Account linking
- B: Create a new OAuth client in the correct Google Cloud project (registered under the other account)
- C: Accept uploading from the `aegntic@gmail.com` channel; rename it in Studio

## YouTube Data API Scope

```
https://www.googleapis.com/auth/youtube.upload    ← upload videos
https://www.googleapis.com/auth/youtube           ← full access
https://www.googleapis.com/auth/youtube.readonly  ← read-only
```

Add these to `scope` parameter during auth or include `youtube` in
`--services` during setup.