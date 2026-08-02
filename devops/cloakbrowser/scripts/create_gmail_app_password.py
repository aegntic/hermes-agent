#!/usr/bin/env python3
"""
CloakBrowser automation to create a Gmail App Password and write smtp_config.json.

Usage:
    python3 create_gmail_app_password.py

Prerequisites:
- User is already logged into the target Gmail account in Brave
- Brave is CLOSED (or we'll get SingletonLock conflicts)
- 2FA is enabled on the Google account (required for App Passwords)

Flow:
1. Launch CloakBrowser against the Brave profile
2. Navigate to https://myaccount.google.com/security
3. Click "App passwords" (may need to search)
4. Create new App Password named "recruit-engine"
5. Copy the generated 16-char password
6. Write smtp_config.json with host/port/user/pass
"""
import asyncio
import json
import os
import sys
from pathlib import Path

from cloakbrowser import launch


BRAVE_PROFILE = Path("/home/ae/.config/BraveSoftware/Brave-Browser/Default")
CLOAK_BINARY = Path("/home/ae/.cloakbrowser/chromium-146.0.7680.177.4/chrome")
SMTP_CONFIG = Path("/home/ae/AE/06_Kali/tools/recruit_engine/smtp_config.json")


def ensure_brave_closed():
    """Kill Brave if running to avoid SingletonLock."""
    import subprocess
    subprocess.run(["pkill", "-f", "brave"], capture_output=True)
    lock = BRAVE_PROFILE / "SingletonLock"
    if lock.exists():
        try:
            lock.unlink()
        except Exception:
            pass


async def main():
    ensure_brave_closed()

    print(f"[+] Using Brave profile: {BRAVE_PROFILE}")
    print(f"[+] Using CloakBrowser binary: {CLOAK_BINARY}")
    print("[+] Launching...")

    browser = await launch(
        headless=False,
        humanize=True,
        human_preset="default",
        executable_path=str(CLOAK_BINARY),
        user_data_dir=str(BRAVE_PROFILE),
        args=[
            "--no-sandbox",
            "--disable-features=NetworkService,NetworkServiceInProcess",
            "--disable-blink-features=AutomationControlled",
            "--disable-background-networking",
        ],
    )

    page = await browser.new_page()

    try:
        # Step 1: Open Google Account security page
        print("[+] Navigating to Google Account security...")
        await page.goto("https://myaccount.google.com/security", wait_until="networkidle")
        await page.wait_for_timeout(3000)

        # Step 2: Find and click "App passwords"
        app_pw_selectors = [
            'a[href*="apppasswords"]',
            'a:has-text("App passwords")',
            'a:has-text("App Passwords")',
            '//a[contains(text(), "App passwords")]',
        ]

        clicked = False
        for sel in app_pw_selectors:
            try:
                if sel.startswith("//"):
                    await page.locator(f"xpath={sel}").click(timeout=3000)
                else:
                    await page.locator(sel).click(timeout=3000)
                clicked = True
                print(f"[+] Clicked App passwords via: {sel}")
                break
            except Exception:
                continue

        if not clicked:
            print("[!] Could not find App passwords link automatically.")
            print("[!] Please click 'App passwords' manually in the browser window.")
            print("[!] Press Enter here when you're on the App Passwords page...")
            input()

        await page.wait_for_timeout(2000)

        # Step 3: Create new App Password
        create_selectors = [
            'button:has-text("Create")',
            'button:has-text("Add")',
            '[aria-label*="Create"]',
            '//button[contains(text(), "Create")]',
        ]

        for sel in create_selectors:
            try:
                if sel.startswith("//"):
                    await page.locator(f"xpath={sel}").click(timeout=3000)
                else:
                    await page.locator(sel).click(timeout=3000)
                print(f"[+] Clicked Create via: {sel}")
                break
            except Exception:
                continue

        await page.wait_for_timeout(1000)

        # Step 4: Enter app name "recruit-engine"
        name_selectors = [
            'input[placeholder*="name" i]',
            'input[aria-label*="name" i]',
            '//input[contains(@placeholder, "name")]',
        ]

        for sel in name_selectors:
            try:
                if sel.startswith("//"):
                    await page.locator(f"xpath={sel}").fill("recruit-engine", timeout=2000)
                else:
                    await page.locator(sel).fill("recruit-engine", timeout=2000)
                print("[+] Filled app name: recruit-engine")
                break
            except Exception:
                continue

        # Step 5: Click Create/Generate
        gen_selectors = [
            'button:has-text("Create")',
            'button:has-text("Generate")',
            '//button[contains(text(), "Create") or contains(text(), "Generate")]',
        ]

        for sel in gen_selectors:
            try:
                if sel.startswith("//"):
                    await page.locator(f"xpath={sel}").click(timeout=3000)
                else:
                    await page.locator(sel).click(timeout=3000)
                print("[+] Clicked Generate")
                break
            except Exception:
                continue

        await page.wait_for_timeout(2000)

        # Step 6: Extract the 16-char password
        password = None
        pw_selectors = [
            'div[role="dialog"] code',
            'div[role="dialog"] [style*="font-family"]',
            '//div[@role="dialog"]//code',
            '//div[contains(@class, "password")]//code',
        ]

        for sel in pw_selectors:
            try:
                if sel.startswith("//"):
                    loc = page.locator(f"xpath={sel}")
                else:
                    loc = page.locator(sel)
                if await loc.count() > 0:
                    text = await loc.first.inner_text()
                    import re
                    match = re.search(r"[a-z]{4}\s+[a-z]{4}\s+[a-z]{4}\s+[a-z]{4}", text)
                    if match:
                        password = match.group(0).replace(" ", "")
                        break
            except Exception:
                continue

        if not password:
            print("[!] Could not auto-extract password.")
            print("[!] Please copy the 16-char password from the dialog and paste it here:")
            password = input("App Password: ").strip().replace(" ", "")

        if len(password) != 16:
            print(f"[!] Password length is {len(password)}, expected 16. Aborting.")
            await browser.close()
            sys.exit(1)

        print(f"[+] Got App Password: {password[:4]}...{password[-4:]}")

        # Get the email from the account page
        await page.goto("https://myaccount.google.com/", wait_until="networkidle")
        await page.wait_for_timeout(2000)
        email_selectors = [
            '[data-email]',
            '//span[contains(@class, "email")]',
        ]
        email = "your-gmail@gmail.com"  # fallback
        for sel in email_selectors:
            try:
                if sel.startswith("//"):
                    email = await page.locator(f"xpath={sel}").get_attribute("data-email") or await page.locator(f"xpath={sel}").inner_text()
                else:
                    email = await page.locator(sel).get_attribute("data-email") || await page.locator(sel).inner_text()
                if "@" in email:
                    break
            except Exception:
                continue

        print(f"[+] Using email: {email}")

        # Step 7: Write smtp_config.json
        config = {
            "host": "smtp.gmail.com",
            "port": 587,
            "username": email,
            "password": password,
            "use_tls": True,
            "from_name": "Recruitment Bot",
        }

        SMTP_CONFIG.parent.mkdir(parents=True, exist_ok=True)
        SMTP_CONFIG.write_text(json.dumps(config, indent=2))
        os.chmod(SMTP_CONFIG, 0o600)
        print(f"[+] Wrote {SMTP_CONFIG} (mode 600)")

        # Step 8: Quick test
        print("[+] Testing SMTP connection...")
        import smtplib
        try:
            with smtplib.SMTP(config["host"], config["port"], timeout=10) as server:
                server.starttls()
                server.login(config["username"], config["password"])
            print("[+] SMTP login SUCCESS")
        except Exception as e:
            print(f"[!] SMTP test failed: {e}")
            print("[!] Config saved anyway. Check 2FA is enabled.")

    finally:
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())