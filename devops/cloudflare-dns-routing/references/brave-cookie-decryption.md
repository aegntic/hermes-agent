# Why cloakbrowser can't reuse Brave (or Chrome) sessions

When you launch a Chromium binary (e.g. from cloakbrowser) against a real Brave or Chrome profile directory, the page loads but the user is logged out of every site. This isn't a browser-bug, it's a design decision in Brave/Chrome that breaks session reuse across binaries.

## What actually happens

1. You `kill` Brave, remove the `SingletonLock`, and launch:
   ```python
   await pw.chromium.launch_persistent_context(
       user_data_dir="/home/ae/.config/BraveSoftware/Brave-Browser/Default",
       executable_path="/home/ae/.cloakbrowser/chromium-*/chrome",
       ...
   )
   ```
2. The browser opens, profile loads, history/bookmarks/extensions all there.
3. You navigate to `https://dash.cloudflare.com/`.
4. The page redirects to `https://dash.cloudflare.com/login?redirect_uri=...`.
5. You look at the `Cookies` SQLite file in the profile dir. **It has rows.** But the browser acts like it's logged out.

## Why

Brave (and Chrome since v80) encrypt the `Cookies` SQLite table with a key derived from:

- The browser binary's signing key
- A per-installation secret stored in `Local State` JSON

When Chromium (cloakbrowser's binary) opens the same `Cookies` file, it sees the encrypted blobs. The decryption key is derived using a different secret (its own `Local State` and its own signed binary). Decryption fails silently. The browser treats the cookies as if they were empty.

Sites with no auth or with non-encrypted session cookies (rare) work fine. **Any site that uses the standard encrypted-cookie path — Cloudflare, Google, GitHub, basically every modern site — appears logged out.**

## Why the skill might say the wrong thing

The cloakbrowser skill (`devops/cloakbrowser/SKILL.md`) lists this in the "Common Pitfalls" section as:

> "Profile copying does not preserve encrypted session cookies — Cloudflare, Google OAuth, and other SSO providers use encrypted cookies that fail to decrypt when the profile is copied to a new directory. The real-profile method (launching directly against the live profile directory) is required for these."

That bullet is correct for **copying** a profile to a new directory. It is **not correct for launching a different binary against the real profile in place**. Both fail to decrypt. The fix isn't "use the real profile, not a copy" — the fix is "use a different auth method" (the API) or "re-login in the new browser, accept the session won't survive a restart."

## Reproduction

```bash
# 1. log into dash.cloudflare.com in real Brave
# 2. kill Brave
rm /home/ae/.config/BraveSoftware/Brave-Browser/Default/SingletonLock

# 3. launch cloakbrowser against the same profile
/usr/bin/python3.13 -c "
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as pw:
        ctx = await pw.chromium.launch_persistent_context(
            user_data_dir='/home/ae/.config/BraveSoftware/Brave-Browser/Default',
            executable_path='/home/ae/.cloakbrowser/chromium-146.0.7680.177.5/chrome',
            headless=False,
        )
        page = await ctx.new_page()
        await page.goto('https://dash.cloudflare.com/548a933e3812ca9cd840b787ca7e1eb1/socialskills.ninja/dns/records')
        print('URL:', page.url)  # will be https://dash.cloudflare.com/login?redirect_uri=...
        await ctx.close()

asyncio.run(main())
"
```

The output URL contains `redirect_uri=`, meaning the dashboard recognized the request as unauthenticated and bounced to login.

## Workarounds (ranked by reliability)

1. **Use the site's API instead of the dashboard.** Always wins. The reason cloakbrowser exists is to script the browser when there's no API, but for most SaaS admin tasks (Cloudflare, Vercel, GitHub, etc.) there IS an API. Use it.

2. **Re-login inside the new browser.** The new browser writes its own encrypted cookies with its own key. This works for the current session, but the cookies it writes are tied to the cloakbrowser binary — they won't decrypt if you launch real Brave later. The two browsers cannot share a session.

3. **Use a different profile dir for cloakbrowser.** Don't share with Brave. Accept that you'll need to log in once per cloakbrowser session.

4. **Use a profile-copy fallback that re-logs in once.** Useful for testing flows, not for production automation. The skill mentions copying `Cookies`, `Local Storage`, `Session Storage`, and `Preferences` — but `Cookies` is encrypted and won't decrypt. You'll re-auth anyway.

## What about Chromium's `--use-fake-ui-for-media-stream` or other flags?

None of the Chromium launch flags change the cookie encryption key. The key is derived from the binary and the local state, not from any launch flag. Don't waste time looking for the magic switch — there isn't one.

## What about turning off encryption?

Brave and Chrome do not expose a flag to disable cookie encryption. Some forks (ungoogled-chromium, Thorium) do, but neither is what's installed here. Even if you could disable encryption, sharing an unencrypted cookie file is a security regression and not worth the tradeoff for the auth-reuse benefit.
