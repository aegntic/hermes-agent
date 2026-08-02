---
name: "OpenCLI Wrapper"
description: "Execute OpenCLI commands to read/search Reddit, Facebook, Instagram, Twitter/X, Xiaohongshu, Xueqiu via your logged-in Chrome session. Use when you need social/web data that official APIs don't provide — search, browse feeds, read comments, get profiles. Requires opencli installed (npm i -g @jackwener/opencli) and Chrome extension connected (opencli doctor shows OK)."
---

# OpenCLI Wrapper

## What This Skill Does

Thin Hermes skill that exposes `opencli` CLI as callable tools. OpenCLI connects to your logged-in Chrome via a browser extension + local daemon, giving read/search access to platforms that block or gate official APIs. No API keys, no SaaS, no rate limits beyond the site itself.

**Platforms covered** (all require you to be logged into the site in Chrome):
- **Reddit** — search, subreddit, read post+comments, hot/popular/frontpage, home feed
- **Facebook** — groups, feed, search, profile, notifications
- **Instagram** — search, profile, user posts, download media, saved collections
- **Twitter/X** — search, user tweets, profile, bookmarks, likes, notifications
- **Xiaohongshu** — login, user notes, whoami
- **Xueqiu** — login, whoami

## Prerequisites

- `npm install -g @jackwener/opencli` (done)
- Chrome with OpenCLI extension installed & connected (`opencli doctor` → "Extension: connected")
- Logged into target platforms in that Chrome profile

## Quick Start

```bash
# Verify setup
opencli doctor

# Reddit search (must be logged into reddit.com in Chrome)
opencli reddit search "cursor agent" --limit 5 -f yaml

# Facebook groups (logged into facebook.com)
opencli facebook groups -f yaml

# Instagram profile (logged into instagram.com)
opencli instagram profile nasa -f yaml

# Twitter search (logged into x.com)
opencli twitter search "openai" --limit 10 -f yaml
```

## Available Commands

### Reddit
```bash
opencli reddit search "query" --limit N -f yaml
opencli reddit subreddit "r/programming" --limit N -f yaml
opencli reddit read "post_url_or_id" -f yaml
opencli reddit hot --limit N -f yaml
opencli reddit home --limit N -f yaml        # requires login (personalized)
opencli reddit frontpage --limit N -f yaml   # /r/all
```

### Facebook
```bash
opencli facebook groups -f yaml
opencli facebook feed --limit N -f yaml
opencli facebook search "query" --limit N -f yaml
opencli facebook profile "username_or_id" -f yaml
opencli facebook notifications --limit N -f yaml
```

### Instagram
```bash
opencli instagram search "query" --limit N -f yaml
opencli instagram profile "username" -f yaml
opencli instagram user "username" --limit N -f yaml
opencli instagram download "post_url" -f yaml
opencli instagram saved --limit N -f yaml
```

### Twitter/X
```bash
opencli twitter search "query" --limit N -f yaml
opencli twitter tweets "username" --limit N -f yaml
opencli twitter profile "username" -f yaml
opencli twitter bookmarks --limit N -f yaml
opencli twitter likes "username" --limit N -f yaml
opencli twitter notifications --limit N -f yaml
```

### Xiaohongshu
```bash
opencli xiaohongshu login
opencli xiaohongshu user "username" -f yaml
opencli xiaohongshu whoami
```

### Xueqiu
```bash
opencli xueqiu login
opencli xueqiu whoami
```

## Output Format

All commands support `-f yaml` (structured, machine-readable) or `-f json`. Default is human-readable text.

## Troubleshooting

### "Extension: disconnected" in `opencli doctor`
1. Open `chrome://extensions`
2. Ensure "OpenCLI" extension is enabled
3. Refresh the page or restart Chrome
4. Run `opencli doctor` again

### "Login required" / 401 errors
Log into the target site (reddit.com, facebook.com, instagram.com, x.com, xiaohongshu.com, xueqiu.com) in the Chrome profile that OpenCLI is connected to. The extension reads your existing session cookies.

### Multiple Chrome profiles
```bash
opencli profile list
opencli profile use <alias>
opencli --profile <alias> reddit search "..."
```

### No output / empty results
- Check you're actually logged in (open the site in Chrome, verify)
- Some endpoints require specific UI state (e.g., Facebook Groups only shows groups you've visited recently)
- Rate limits: don't hammer — space calls 2-3s apart

## How It Works

OpenCLI runs a local daemon (port 19825) that talks to the Chrome extension via CDP. The extension runs in your browser context, so it has your full logged-in session — cookies, localStorage, everything. Commands are deterministic adapters that navigate, extract, and return structured data. No cloud, no keys, no middleman.

## Related Skills

- `postiz-self-host` — official API posting/scheduling (complementary: Postiz writes, OpenCLI reads)
- `xurl` / `x-cli` — Twitter/X via official API
- `cloakbrowser` / `patchright` — headless scraping when you need unattended

## Notes

- **Not for posting** — OpenCLI is read/search only. Use Postiz / official APIs for publishing.
- **Desktop only** — requires Chrome with extension. Won't work on headless servers.
- **Cookie/extension boundary** — the extension only sees what your Chrome profile sees. Incognito, different profiles, or logged-out sessions won't work.