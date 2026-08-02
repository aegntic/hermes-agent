---
name: browser-session-cli
description: >
  Tools that expose authenticated browser sessions as CLI commands via a Chrome
  extension + local daemon bridge. The canonical example is OpenCLI
  (@jackwener/opencli): install the npm package, add the Chrome extension, log
  into sites in Chrome, then run `opencli reddit search "query"` — the CLI
  reads/writes through your live browser session. No API keys, no SaaS, no
  headless browser detection. Covers Facebook, Instagram, Reddit, Twitter/X,
  Xiaohongshu, Xueqiu, Weibo, Bilibili, LinkedIn, and more.
  Use when you need read/write on platforms that lack usable public APIs or
  where official APIs are rate-limited, review-gated, or missing endpoints
  (e.g. Reddit search, FB Groups, IG profile scrape, XHS search).
---
# Browser-Session CLI Tools

## The Pattern

```
Chrome Extension (reads/writes DOM via your logged-in session)
       ↑↓ WebSocket / HTTP
Local Daemon (port ~19825, auto-started)
       ↑↓ stdin/stdout
CLI Binary (npm global: @jackwener/opencli)
```

You log into `facebook.com` / `reddit.com` / `x.com` / `xiaohongshu.com` **once in Chrome**. The extension sees your cookies + DOM. The CLI becomes a typed interface to those pages.

## Canonical Tool: OpenCLI

**Install:**
```bash
node --version  # must be >= 20
npm install -g @jackwener/opencli
opencli doctor  # verifies daemon + extension
```

**Chrome Extension:** [Web Store link](https://chromewebstore.google.com/detail/opencli/ildkmabpimmkaediidaifkhjpohdnifk) — install, pin, done.

**Verify:**
```
opencli doctor
# [OK] Daemon: running on port 19825
# [OK] Extension: connected (v1.x.x)
# Profiles: • <id>: connected
```

## Platform Coverage (cookie = uses your Chrome session)

| Platform | Key Commands | Auth |
|----------|--------------|------|
| **Reddit** | `search`, `subreddit`, `read`, `hot`, `home`, `frontpage`, `popular` | cookie |
| **Facebook** | `groups`, `feed`, `search`, `profile`, `notifications`, `events` | cookie |
| **Instagram** | `search`, `profile`, `user` (recent posts), `download`, `saved` | cookie |
| **Twitter/X** | `search`, `tweets`, `profile`, `bookmarks`, `likes`, `notifications` | cookie |
| **Xiaohongshu** | `login`, `user`, `whoami` | cookie |
| **Xueqiu** | `login`, `whoami` | cookie |
| **Weibo** | `feed`, `user`, `user-posts`, `comments`, `publish` | cookie |
| **Bilibili** | `hot`, `search`, `video`, `user` | cookie |
| **LinkedIn** | `inbox`, `salesnav-inbox`, `salesnav-thread` | cookie |

Full list: `opencli list`

## Usage Patterns

**Search Reddit (logged in):**
```bash
opencli reddit search "cursor agent" --limit 10 -f yaml
```

**Read a subreddit:**
```bash
opencli reddit subreddit locals --limit 20 -f json
```

**Get FB Group feed:**
```bash
opencli facebook groups -f yaml
opencli facebook feed --group-id <id> -f yaml
```

**IG profile + recent posts:**
```bash
opencli instagram profile nasa -f yaml
opencli instagram user nasa --limit 12 -f json
```

**X search:**
```bash
opencli twitter search "langchain" --limit 20 -f yaml
```

**Output formats:** `-f yaml` (default), `-f json`, `-f csv`, `-f table`

## Multi-Profile Support

```bash
opencli profile list
opencli profile rename <contextId> work
opencli profile use work
opencli --profile work reddit search "query"
```

## Integration with Agents

Wrap as a tool skill — the CLI *is* the tool. Example skill shape:

```yaml
# skills/browser-session-cli/scripts/opencli-reddit-search.sh
#!/usr/bin/env bash
set -euo pipefail
QUERY="${1:-}"
LIMIT="${2:-10}"
opencli reddit search "$QUERY" --limit "$LIMIT" -f json
```

Agent calls: `bash ~/.hermes/skills/browser-session-cli/scripts/opencli-reddit-search.sh "query" 10`

## Pitfalls & Gotchas

- **Chrome must be running** with the extension connected. Daemon auto-starts on first `opencli` call.
- **Cookie commands only work if you're logged in** in that Chrome profile. `opencli facebook login` opens the login page and waits.
- **Rate limits = the site's own limits**. No extra quota, but also no API key to rotate.
- **Extension updates** may break connectivity — `opencli doctor` diagnoses; reinstall extension if needed.
- **Not for unattended servers** (needs GUI Chrome). For headless, use `cloakbrowser`/`patchright` skills instead.
- **Node >= 20 required**. Ubuntu 22.04 ships Node 18 — use `fnm`/`nvm` or the OpenCLIApp desktop bundle.
- **Windows**: works via npm global; daemon uses named pipes instead of localhost port.

## When NOT to Use

- Official API exists and is sufficient (Postiz, Twitter API v2, Reddit API with token)
- Unattended/headless environments (CI, servers without display)
- High-volume scraping (browser session is slower than API)
- When you need to run without user's Chrome profile

## Related Skills

- `computer-use` — background desktop automation (cua-driver), different architecture
- `cloakbrowser` / `patchright` — headless browser automation, no user session
- `webapp-testing` — local webapp testing via browser
- `postiz-self-host` — official API posting/scheduling (complementary: Postiz for APIs, OpenCLI for browser-only surfaces)