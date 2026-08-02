---
name: cloakbrowser
description: Mandatory rules and patterns for all browser automation in this environment. All Hermes browser activity must exclusively use CloakBrowser.
---

# CloakBrowser Usage Policy

**Hard rule**: Every browser automation task MUST use CloakBrowser. Never use the built-in `browser_*` tools or raw Playwright `chromium.launch()`.

## Launch Pattern

```python
from cloakbrowser import launch

browser = launch(
    headless=False,           # or True for production
    humanize=True,            # recommended for anti-detection
    human_preset="default"    # or "careful"
)
page = browser.new_page()
```

### Async / Playwright Direct Launch (when sync API fails)

The `cloakbrowser.launch()` function uses Playwright's **sync** API internally. If you are already inside an `asyncio` event loop (e.g., inside an `async def main()`), this will raise:

```
playwright._impl._errors.Error: It looks like you are using Playwright Sync API inside the asyncio loop.
Please use the Async API instead.
```

**Fix**: Use `async_playwright()` directly with the CloakBrowser binary:

```python
from playwright.async_api import async_playwright

async with async_playwright() as pw:
    browser = await pw.chromium.launch_persistent_context(
        user_data_dir=str(BRAVE_PROFILE),
        executable_path=str(CLOAK_BINARY),
        headless=False,
        args=[
            "--no-sandbox",
            "--disable-features=NetworkService,NetworkServiceInProcess",
            "--disable-blink-features=AutomationControlled",
            "--disable-background-networking",
        ],
    )
    page = await browser.new_page()
    # ... work ...
    await browser.close()
```

## Reusing Existing Sessions (Brave / Chrome profiles)

**Preferred method**: When Brave is closed, launch directly against the real profile directory (no copy). This preserves login state most reliably.

```python
brave_profile = "/home/ae/.config/BraveSoftware/Brave-Browser/Default"
cloak_binary = "/home/ae/.cloakbrowser/chromium-146.0.7680.177.4/chrome"

context = p.chromium.launch_persistent_context(
    user_data_dir=brave_profile,           # real profile, not a copy
    executable_path=cloak_binary,
    headless=False,
    args=[
        "--no-sandbox",
        "--disable-features=NetworkService,NetworkServiceInProcess",
        "--disable-blink-features=AutomationControlled",
        "--disable-background-networking",
    ],
)
```

**Fallback**: If the real profile is locked or causes issues, fall back to a minimal copy of only `Cookies`, `Local Storage`, `Session Storage`, and `Preferences`.

## Common Pitfalls

- `ERR_NETWORK_CHANGED` during `goto` — transient on some networks. Implement 3–4 retries with short delays. Adding `--disable-features=NetworkService,NetworkServiceInProcess` and `--disable-background-networking` reduces occurrence.

  **Retry pattern:**
  ```python
  for attempt in range(4):
      try:
          # domcontentloaded, NOT networkidle — SPAs keep polling and never reach networkidle
          await page.goto(url, wait_until="domcontentloaded", timeout=30000)
          break
      except Exception as e:
          if "ERR_NETWORK_CHANGED" in str(e) and attempt < 3:
              print(f"[!] Network changed (attempt {attempt+1}/4), retrying...")
              await page.wait_for_timeout(2000)
          else:
              raise
  # then wait for the SPA to render
  await page.wait_for_timeout(8000)
  ```

- **Fragile selectors on Google/App Password pages** — The "App passwords" link and password display dialog change frequently and vary by locale/account type. Auto-clicking is unreliable.

  **Workaround**: Navigate to the page, wait 20–30 seconds for manual click, then try selectors once more:
  ```python
  await page.goto("https://myaccount.google.com/security")
  await page.wait_for_timeout(30000)  # manual intervention window
  # retry selectors once
  ```

- **Non-interactive terminal** — `input()` raises `EOFError` in this environment. For credential entry, use environment variables instead:
  ```bash
  export SMTP_USER="your@gmail.com"
  export SMTP_PASS="xxxx xxxx xxxx xxxx"
  python3 script.py  # reads from os.environ
  ```

- **SMTP config requires `from_addr`** — The `SMTPConfig` pydantic model requires `from_addr` (not just `from_name`):
  ```json
  {
    "host": "smtp.gmail.com",
    "port": 587,
    "username": "your@gmail.com",
    "password": "xxxx...",
    "from_addr": "your@gmail.com",
    "from_name": "Recruitment Bot",
    "use_tls": true
  ## Common Pitfalls

  - `ERR_NETWORK_CHANGED` during `goto` — transient on some networks. Implement 3–4 retries with short delays. Adding `--disable-features=NetworkService,NetworkServiceInProcess` and `--disable-background-networking` reduces occurrence.
  - Full profile copies are slow and heavy. Only copy when session reuse is required.
  - Always kill the source browser (Brave/Chrome) before launching against its profile.
  - **Profile copying does not preserve encrypted session cookies** — Cloudflare, Google OAuth, and other SSO providers use encrypted cookies that fail to decrypt when the profile is copied to a new directory. The real-profile method (launching directly against the live profile directory) is required for these.
  - **Real-profile method does NOT guarantee encrypted-cookie decryption either** — the Brave `Cookies` SQLite file is encrypted with a key bound to native Brave's binary/keychain. A non-native Chromium (cloakbrowser's bundled binary) reads the file but cannot decrypt the values, so authenticated sites redirect to `/login?redirect_uri=...` even when launched against the live profile. **Empirically observed**: launching cloakbrowser against the real `~/.config/BraveSoftware/Brave-Browser/Default` with a working Brave Cloudflare session still lands on the sign-in page (10+ "login" tokens in the rendered DOM, no zone data). Do not try to re-login inside cloakbrowser — the new session will not survive a future launch either, because the same key-binding applies to writes. **Use the API token path instead** (`/usr/bin/python3.13` + `requests` against the official API). See `references/encrypted-cookie-failure.md` for the full diagnostic and the API-fallback pattern.
  - **Google OAuth → Cloudflare session separation** — Logging into Cloudflare via "Continue with Google" creates a Cloudflare-specific session token that is separate from the Google session. Copying the Chrome/Brave profile preserves the Google login but NOT the Cloudflare session.
  - **`wait_until="networkidle"` times out on Cloudflare's React SPA** — the dashboard keeps polling and never reaches network-idle. 45s timeout fires. Use `wait_until="domcontentloaded"` + an explicit `await page.wait_for_timeout(8000)` for the React tree to mount before reading state. Same applies to most modern SPAs.
  - **Sandboxed `execute_code` cannot import `playwright`** — playwright is installed under `/home/ae/.local/lib/python3.13/site-packages`, but `execute_code` runs in the project `venv` and cannot see it (`ModuleNotFoundError`). Run cloakbrowser scripts from `terminal` via `/usr/bin/python3.13 /path/to/script.py` instead of trying to import inside `execute_code`. The system `/usr/bin/python3.13` resolves the user-site path correctly.
  - The user has explicitly mandated that **all** browser activity must go through CloakBrowser. Never fall back to built-in browser tools.

  ## Playwright Sync vs Async API (Critical)

  **The `cloakbrowser.launch()` helper uses Playwright's Sync API internally.** It cannot be called from inside an `asyncio` event loop — it will raise:

  ```
  playwright._impl._errors.Error: It looks like you are using Playwright Sync API inside the asyncio loop.
  Please use the Async API instead.
  ```

  **Workaround**: Use `playwright.async_api.async_playwright` directly with `launch_persistent_context` against the CloakBrowser binary + Brave profile:

  ```python
  from playwright.async_api import async_playwright

  async with async_playwright() as pw:
      browser = await pw.chromium.launch_persistent_context(
          user_data_dir=str(BRAVE_PROFILE),
          executable_path=str(CLOAK_BINARY),  # e.g. ~/.cloakbrowser/chromium-*/chrome
          headless=False,
          args=[
              "--no-sandbox",
              "--disable-features=NetworkService,NetworkServiceInProcess",
              "--disable-blink-features=AutomationControlled",
              "--disable-background-networking",
          ],
      )
      page = await browser.new_page()
      # ... your automation ...
      await browser.close()
  ```

  This pattern:
  - Avoids the sync/async conflict entirely
  - Reuses the real Brave profile (preserves Google/Cloudflare sessions)
  - Inherits CloakBrowser's anti-detection flags via the binary

  **Retry wrapper for `ERR_NETWORK_CHANGED`:**

  ```python
  for attempt in range(4):
      try:
          # domcontentloaded, NOT networkidle (SPAs keep polling)
          await page.goto(url, wait_until="domcontentloaded", timeout=30000)
          break
      except Exception as e:
          if "ERR_NETWORK_CHANGED" in str(e) and attempt < 3:
              await page.wait_for_timeout(2000)
          else:
              raise
  ```

## User Mandate

"All Hermes browser activity should ONLY use cloakbrowser --global". This rule takes absolute precedence.

**Tool Suggestion Rule (user-mandated)**: Always suggest CloakBrowser or Patchright over raw Playwright or built-in `browser_*` tools. Never default to playwright or the generic browser tools even when the task appears simple.

### Agent browser automation vs repo-internal Playwright (common confusion)

A repo may declare `playwright` as its OWN capture/test dependency (e.g. `ditto.site`'s
compiler calls `playwright.chromium.launch()` for its capture engine and browser-gated tests).
That is the repo's code, NOT agent browser automation:

- When RUNNING a repo's own tests or `npm run clone` that need a browser, install the repo's
  playwright Chromium (`npx playwright install chromium` + `chromium-headless-shell`). This is a
  repo dependency, not a tooling choice — do NOT try to migrate it to cloakbrowser unless the
  user explicitly asks. (The user's "we don't use playwright" refers to YOUR automation, not the
  repo's internal engine.)
- When YOU (the agent) need to drive a browser — capture a site for aesthetic-blanks, inspect a
  page, reuse a logged-in profile — ALWAYS use cloakbrowser (patchright as fallback). Never call
  raw `playwright.chromium.launch()` from agent code. Suggest cloakbrowser/patchright over raw
  playwright every time, even for "simple" tasks.

If a user says "we don't use playwright, we use cloakbrowser" — they mean YOUR automation, not
the repo's internal engine. Don't argue; just don't reach for playwright in agent code. The
repo's own playwright usage is separate and stays as-is. See `website-parts-cloner` for the
capture pipeline that uses cloakbrowser correctly.

## Full-depth site capture for aesthetic-blanks

When the task is consuming a live site into `aegntic/aesthetic-blanks` (parts-clone / website-parts-cloner):

1. Load skill `website-parts-cloner` and follow its pipeline (capture → scaffold → build → push).
2. Use CloakBrowser crawl only — see that skill's `scripts/capture_site.py` and `references/capture-fields.md`.
3. Do not use Hermes `browser_*` for the multi-page crawl; scripted CloakBrowser is the path of record.

## References

- `references/brave-profile-reuse.md` — detailed Brave → CloakBrowser session transfer patterns
- `references/encrypted-cookie-failure.md` — when browser rehydration fails (Brave keychain / cookie encryption), diagnostic + API-token fallback
- `references/network-error-workarounds.md` — handling ERR_NETWORK_CHANGED and similar, plus Gmail App Password automation pattern
- `references/singletonlock-workarounds.md` (moved from absorbed skill)
- `scripts/create_app_password.py` — full Gmail App Password automation with network retries and selector fallbacks
- `scripts/write_smtp_config.py` — pragmatic env-var fallback for non-interactive contexts
- `references/gmail-app-password-automation.md` — Gmail App Password creation patterns
- `references/singletonlock-workarounds.md` — SingletonLock handling

## Automation Enforcement Patterns (absorbed from cloakbrowser-automation)

- Never use built-in `browser_*` tools for production or protected-site work (especially X/Grok/Supergrok, Cloudflare-protected, or login-walled domains).
- When `browser_navigate` fails with WebSocket/MCP connection errors, immediately abandon the generic browser tools and switch to direct CloakBrowser + Playwright launch.
- Always launch with `headless=False` and `humanize=True` unless explicitly told otherwise.
- When reusing an existing logged-in browser (Brave/Chrome), clean `SingletonLock` first.
- Prefer minimal profile copies when full profile reuse triggers process singleton conflicts.
- For Supergrok / Grok Tasks extraction or X-velocity intelligence, default to CloakBrowser binary + persistent context.
- **Extraction tasks rule**: Never declare a Supergrok/Grok task extraction "complete" based solely on prior local files. Always perform a fresh live navigation to https://grok.com/tasks (or equivalent) first, report the visible task list, then compare against any existing artifacts. Local `full_task.md` files are frequently stale or partial.
- SingletonLock handling: remove before launch with `os.remove(f"{brave_profile}/SingletonLock")` if exists.
- Reference: `references/singletonlock-workarounds.md` (moved from absorbed skill)

## Browser Tool Scope Clarification

Hermes browser tools (`computer_use`, `browser_navigate`, `browser_click`, etc.) are for inspecting and operating visible browser UI — they do **not** execute Playwright code. When the task needs `launch()`, `new_page()`, or persistent context, drive CloakBrowser from `execute_code` or a standalone script instead of trying to run Playwright logic through the read-only browser tools.

- Use `browser_*` / `computer_use` for UI observation and simple flows.
- Use `execute_code` when the task requires `from cloakbrowser import launch` or `from playwright.async_api import async_playwright`.
- Confirm browser shutdown with both tool-level close/stop and process checks before switching profiles.

## Browser Stop / Close vs Process Shutdown

`browser_stop_gently` and `browser_close` do not reliably terminate the browser process or flush all internal state, especially when reusing profiles or reconnecting. After automation work, also stop the underlying process when possible before giving up the profile. Otherwise the next profile-launch can inherit stale locks/sessions.

Thin restart pattern:
1. Stop via the browser tool once (`browser_stop_gently` or `browser_close`).
2. If reluanch fails or reads show stale state, stop via shell/process method instead of looping retries.

## Support Files

- `scripts/recruit-app` — Intuitive CLI wrapper for the recruitment engine (Streams A/B, dashboard, init, discover, draft, ad-write). Run with `./recruit-app` from workspace root for interactive menu, or `./recruit-app <command>` for direct commands. Depends on CloakBrowser for Gmail App Password flows via `init`.