# Gmail App Password Automation with CloakBrowser

## Patterns Learned (2026-06-17)

### 1. Use async Playwright API directly
The `cloakbrowser.launch()` wrapper uses sync API. In async contexts, use:
```python
from playwright.async_api import async_playwright

async with async_playwright() as pw:
    browser = await pw.chromium.launch_persistent_context(
        user_data_dir=BRAVE_PROFILE,
        executable_path=CLOAK_BINARY,
        headless=False,
        args=[...],
    )
```

### 2. Manual intervention for Google App Passwords
Google's App Password UI changes frequently. Selectors are unreliable.

**Robust pattern**: Navigate → wait 30s for manual click → retry selectors once:
```python
await page.goto("https://myaccount.google.com/security")
await page.wait_for_timeout(30000)  # user clicks "App passwords" manually
# then retry selectors for "Create" button, name field, etc.
```

### 3. Non-interactive terminal → use env vars
`input()` raises `EOFError`. Read credentials from environment:
```bash
export SMTP_USER="your@gmail.com"
export SMTP_PASS="xxxx xxxx xxxx xxxx"
python3 script.py  # reads os.environ
```

### 4. SMTP config schema requires `from_addr`
The `SMTPConfig` pydantic model requires `from_addr` (not just `from_name`):
```json
{
  "host": "smtp.gmail.com",
  "port": 587,
  "username": "your@gmail.com",
  "password": "xxxx...",
  "from_addr": "your@gmail.com",
  "from_name": "Recruitment Bot",
  "use_tls": true
}
```

### 5. Selector strategies for Google security pages
```python
app_pw_selectors = [
    'a[href*="apppasswords"]',
    'a:has-text("App passwords")',
    'a:has-text("App Passwords")',
    '//a[contains(text(), "App passwords")]',
]
# Try multiple, fail gracefully to manual intervention
```

### 6. Kill Brave + remove SingletonLock before launch
```python
import subprocess
subprocess.run(["pkill", "-f", "brave"], capture_output=True)
lock = BRAVE_PROFILE / "SingletonLock"
if lock.exists():
    lock.unlink()
```

### 7. ERR_NETWORK_CHANGED retry (4 attempts)
```python
for attempt in range(4):
    try:
        await page.goto(url, wait_until="networkidle", timeout=30000)
        break
    except Exception as e:
        if "ERR_NETWORK_CHANGED" in str(e) and attempt < 3:
            await page.wait_for_timeout(2000)
        else:
            raise
```

### 8. Test SMTP connection after config write
```python
import smtplib
with smtplib.SMTP(cfg.host, cfg.port, timeout=10) as server:
    server.starttls()
    server.login(cfg.username, cfg.password)
```