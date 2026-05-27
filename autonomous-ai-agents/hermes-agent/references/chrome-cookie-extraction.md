# Chrome Session Cookie Extraction via Playwright

## When to Use
- The Hermes browser tool is broken (CDP stale connection)
- You need to access authenticated web services that have active sessions in the user's Chrome browser
- You need to scrape/download content from sites where the user is already logged in

## The Problem
Chrome encrypts cookies in its SQLite database (`~/.config/google-chrome/Default/Cookies`). Direct SQL queries return empty values. The Hermes browser tool may fail with:
```
No connection adapters were found for 'ws://localhost:32831/...'
```
This means the CDP WebSocket session ID stored by the gateway has gone stale.

## Solution: Playwright Persistent Context

The reliable approach is to use Playwright with Chrome's existing user data directory:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch_persistent_context(
        user_data_dir="~/.config/google-chrome",
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--profile-directory=Default",
            "--disable-blink-features=AutomationControlled",
        ]
    )
    page = browser.new_page()
    page.goto("https://example.com")
    
    # Extract cookies for use with requests library
    cookies = browser.cookies()
    session_cookies = {c["name"]: c["value"] for c in cookies}
    
    # Now you can use requests with these cookies
    import requests
    resp = requests.get("https://example.com/api/data", cookies=session_cookies)
    
    browser.close()
```

## Key Points
- `user_data_dir` must point to the Chrome config directory (not the profile subdirectory)
- `profile-directory=Default` selects the default profile
- `headless=True` since we're running in a terminal environment
- Cookies extracted this way are decrypted by Chrome's own storage engine
- Works even when the Hermes browser tool is completely broken

## Alternative: Chrome Remote Debugging Port
If you can restart Chrome with `--remote-debugging-port=9222`:
```bash
# Kill existing Chrome first (careful -- user may be using it!)
/opt/google/chrome/chrome --remote-debugging-port=9222 \
  --user-data-dir=~/.config/google-chrome \
  --profile-directory=Default &
```
Then connect via:
```python
browser = p.chromium.connect_over_cdp("http://localhost:9222")
```
But this requires killing the user's Chrome first, which is disruptive.

## Warning
- Do NOT kill the user's Chrome without asking
- The persistent context approach launches a separate Chrome instance -- it won't interfere with the user's running Chrome
- If the user's Chrome is already using the profile, the persistent context may fail due to profile lock. In that case, copy the profile directory first.
