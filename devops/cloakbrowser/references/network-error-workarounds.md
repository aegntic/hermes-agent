# Handling ERR_NETWORK_CHANGED with CloakBrowser

This error frequently appears when using `launch_persistent_context` with a copied Brave profile.

**Quick mitigations (in order of preference):**

1. Retry the `goto` with exponential backoff — the error is often transient.

   ```python
   for attempt in range(4):
       try:
           await page.goto(url, wait_until="networkidle", timeout=30000)
           break
       except Exception as e:
           if "ERR_NETWORK_CHANGED" in str(e) and attempt < 3:
               print(f"Network changed (attempt {attempt+1}/4), retrying...")
               await page.wait_for_timeout(2000)
           else:
               raise
   ```

2. Add these launch args (already in skill defaults):
   ```python
   args=[
       "--no-sandbox",
       "--disable-features=NetworkService,NetworkServiceInProcess",
       "--disable-blink-features=AutomationControlled",
       "--disable-background-networking",
   ]
   ```

3. Reduce stealth pressure: try `humanize=False` on the first attempt.
4. Use a fresh temp profile instead of copying the full Brave profile.

This error does **not** mean CloakBrowser is broken — it is an interaction between the stealth binary, profile copy, and network stack.

---

## Gmail App Password Automation Pattern

When automating Google App Password creation via CloakBrowser against a logged-in Brave profile:

- **Prerequisites**: Brave must be CLOSED (kill + remove SingletonLock). 2FA must be enabled on the Google account.
- **Profile reuse**: Launch directly against the live `~/.config/BraveSoftware/Brave-Browser/Default` profile with `launch_persistent_context` — copying breaks encrypted cookies.
- **Selectors are fragile**: Google's UI changes. Use multiple fallback selectors and always include a manual-intervention timeout fallback (30s wait then re-scan).
- **Password extraction**: The 16-char password appears in a dialog. Try multiple selectors (`div[role="dialog"] code`, xpath to code, class-based). If auto-extraction fails, fall back to manual input.
- **Required JSON fields**: `smtp_config.json` for recruit-engine requires `from_addr` (not just `username`/`from_name`).

See `scripts/create_app_password.py` in the mission workspace for the full pattern (worked after network retries added).

**Key lesson**: The automated approach hit `EOFError` on `input()` because the terminal isn't interactive in subagent context. The pragmatic fallback is a tiny env-var script (`write_smtp_config.py`) that the user runs manually after creating the App Password in their browser.

---

## Non-Interactive Context Pitfall

Avoid `input()` / `read` in scripts that may run in non-interactive contexts (subagent terminals, cron, CI). Use environment variables instead:

```python
# Instead of:
email = input("Gmail address: ")

# Use:
email = os.environ.get("SMTP_USER", "").strip()
```

The `scripts/write_smtp_config.py` pattern (env vars + validation) is the portable approach that works in any context.
