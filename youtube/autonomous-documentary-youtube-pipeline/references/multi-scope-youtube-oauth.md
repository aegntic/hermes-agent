# Adding YouTube Scopes to Google OAuth Token

## Problem
The initial Google OAuth token only had workspace scopes (gmail, calendar, drive, etc.) but no YouTube API scopes. The publisher couldn't upload videos.

## Solution

### Step 1: Add YouTube scopes to the Google Workspace setup script
Edit `~/.hermes/skills/productivity/google-workspace/scripts/setup.py`:

```python
SCOPES = [
    ...existing workspace scopes...,
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube",
]
```

### Step 2: Revoke existing token
```bash
python3 ~/.hermes/skills/productivity/google-workspace/scripts/setup.py --revoke
```

### Step 3: Generate new auth URL with YouTube scopes
```bash
python3 ~/.hermes/skills/productivity/google-workspace/scripts/setup.py --auth-url
```

### Step 4: Complete OAuth flow in browser
Visit the URL, complete Google consent, and paste back the redirect URL with the auth code.

### Step 5: Exchange code for token
```bash
python3 ~/.hermes/skills/productivity/google-workspace/scripts/setup.py --auth-code "4/0Aeo..."
```

## Note: Token Refresh Issue
When refreshing the token, the `google-auth` library sends all scopes back. If Google rejects the youtube scopes on refresh, the refresh fails. This was fixed by:

1. Calling `Credentials.from_authorized_user_info(token_data)` **without** passing scopes
2. Using the youtube scopes only in the actual API call context
3. The token itself stores the actual granted scopes

## Date
2026-05-09