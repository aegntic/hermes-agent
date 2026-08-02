# CloakBrowser: Google OAuth & App Password Automation

## Prerequisites

- Brave CLOSED (`pkill -f brave` + remove `SingletonLock`)
- Target Google account logged into Brave
- 2FA enabled on Google account (required for App Passwords)
- CloakBrowser binary available at `~/.cloakbrowser/chromium-*/chrome`

## Launch Pattern for OAuth Sessions

```python
from playwright.async_api import async_playwright

BRAVE_PROFILE = Path("/home/ae/.config/BraveSoftware/Brave-Browser/Default")
CLOAK_BINARY = Path("/home/ae/.cloakbrowser/chromium-146.0.7680.177.4/chrome")

async with async_playwright() as pw:
    # Remove SingletonLock first
    lock = BRAVE_PROFILE / "SingletonLock"
    if lock.exists():
        lock.unlink()

    browser = await pw.chromium.launch_persistent_context(
        user_data_dir=str(BRAVE_PROFILE),    # LIVE profile — preserves encrypted cookies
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
    # ... navigation
```

## ERR_NETWORK_CHANGED Retry Pattern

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

## Google App Password UI Automation

**Selectors are fragile — always use fallbacks:**

```python
# Find "App passwords" link
selectors = [
    'a[href*="apppasswords"]',
    'a:has-text("App passwords")',
    'a:has-text("App Passwords")',
    '//a[contains(text(), "App passwords")]',
]
for sel in selectors:
    try:
        await (page.locator(f"xpath={sel}") if sel.startswith("//") else page.locator(sel)).click(timeout=3000)
        break
    except:
        continue

# Create new App Password
create_selectors = [
    'button:has-text("Create")',
    'button:has-text("Add")',
    '[aria-label*="Create"]',
    '//button[contains(text(), "Create")]',
]

# Name field
name_selectors = [
    'input[placeholder*="name" i]',
    'input[aria-label*="name" i]',
    '//input[contains(@placeholder, "name")]',
]

# Generate/Create button
gen_selectors = [
    'button:has-text("Create")',
    'button:has-text("Generate")',
    '//button[contains(text(), "Create") or contains(text(), "Generate")]',
]

# Password extraction (16 chars in format: xxxx xxxx xxxx xxxx)
pw_selectors = [
    'div[role="dialog"] code',
    'div[role="dialog"] [style*="font-family"]',
    '//div[@role="dialog"]//code',
    '//div[contains(@class, "password")]//code',
]

password = None
for sel in pw_selectors:
    loc = page.locator(f"xpath={sel}") if sel.startswith("//") else page.locator(sel)
    if await loc.count() > 0:
        text = await loc.first.inner_text()
        match = re.search(r"[a-z]{4}\s+[a-z]{4}\s+[a-z]{4}\s+[a-z]{4}", text)
        if match:
            password = match.group(0).replace(" ", "")
            break

# Fallback: manual input if auto-extraction fails
if not password:
    password = input("App Password: ").strip().replace(" ", "")
```

## Required SMTP Config Fields

The `recruit-engine` expects these fields in `smtp_config.json`:

```json
{
  "host": "smtp.gmail.com",
  "port": 587,
  "username": "user@gmail.com",
  "password": "xxxxxxxxxxxxxxxx",
  "from_addr": "user@gmail.com",      // REQUIRED (not just username/from_name)
  "from_name": "Recruitment Bot",
  "use_tls": true
}
```

## Non-Interactive Fallback Pattern

Automation hits `EOFError` on `input()` in subagent terminals. Use env-var script instead:

```bash
# User runs manually after creating App Password in browser
export SMTP_USER="gmail@gmail.com"
export SMTP_PASS="xxxx xxxx xxxx xxxx"
python3 scripts/write_smtp_config.py
```

```python
# scripts/write_smtp_config.py
import os, json, re, smtplib, sys

email = os.environ.get("SMTP_USER", "").strip()
pw_raw = os.environ.get("SMTP_PASS", "").strip()

pw = pw_raw.replace(" ", "")
if len(pw) != 16 or not re.fullmatch(r"[a-z]{16}", pw):
    sys.exit("Password must be 16 lowercase letters")

config = {"host": "smtp.gmail.com", "port": 587, "username": email,
          "password": pw, "from_addr": email, "from_name": "Recruitment Bot", "use_tls": True}

Path("smtp_config.json").write_text(json.dumps(config, indent=2))
os.chmod("smtp_config.json", 0o600)

# Test
with smtplib.SMTP(config["host"], config["port"]) as s:
    s.starttls()
    s.login(config["username"], config["password"])
print("SMTP login SUCCESS")
```

## Key Lessons

1. **Encrypted cookies break on profile copy** — must launch against live `~/.config/BraveSoftware/Brave-Browser/Default`
2. **Google UI changes frequently** — multiple fallback selectors + manual timeout fallback essential
3. **Subagent terminals aren't interactive** — never use `input()`, use env vars
3. **`from_addr` is required** — not inferred from `username` in the schema
4. **Test SMTP before proceeding** — validate config immediately after creation