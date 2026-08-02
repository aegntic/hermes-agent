---
name: cloakbrowser-automation
description: "Mandatory use of CloakBrowser for all browser automation tasks. Enforces headed + humanize mode and real profile reuse patterns."
---

# CloakBrowser Automation

All browser activity must go through CloakBrowser (`from cloakbrowser import launch`).

## Core Rules
- Never use built-in `browser_*` tools for production or protected-site work (especially X/Grok/Supergrok, Cloudflare-protected, or login-walled domains).
- When `browser_navigate` fails with WebSocket/MCP connection errors (e.g. `localhost:32831`), immediately abandon the generic browser tools and switch to direct CloakBrowser + Playwright launch.
- Always launch with `headless=False` and `humanize=True` unless explicitly told otherwise.
- When reusing an existing logged-in browser (Brave/Chrome), clean `SingletonLock` first.
- Prefer minimal profile copies when full profile reuse triggers process singleton conflicts.

## Trigger: Supergrok / Grok Tasks extraction
For any task involving `grok.com/tasks`, SolanaGhostHunter, ghost wallet scanners, or X-velocity intelligence extraction, default to CloakBrowser binary + persistent context. Do not attempt to repair the browser_* tool transport.

## Launch Pattern (recommended)
```python
from playwright.sync_api import sync_playwright
# or from cloakbrowser import launch when simple

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=profile_path,
        executable_path=cloak_binary,
        headless=False,
        args=["--no-sandbox", "--disable-features=NetworkService,NetworkServiceInProcess"]
    )
```

## SingletonLock Handling
Always remove before launch:
```python
lock = f"{brave_profile}/SingletonLock"
if os.path.exists(lock):
    os.remove(lock)
```

## References
- `references/singletonlock-workarounds.md` — Known patterns for profile reuse conflicts.
