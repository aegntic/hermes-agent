#!/usr/bin/env python3
"""
Write smtp_config.json from environment variables for live SMTP validation.

Usage:
  export SMTP_USER="your@gmail.com"
  export SMTP_PASS="xxxx xxxx xxxx xxxx"
  python3 scripts/write_smtp_config.py

Or create a .env file with those two variables and source it.
"""
import json
import os
import re
import sys
from pathlib import Path

# Default path - override with RECRUIT_SMTP_CONFIG_PATH env var
SMTP_CONFIG = Path(os.environ.get("RECRUIT_SMTP_CONFIG_PATH", 
    Path(__file__).parent.parent.parent.parent / "tools/recruit_engine/smtp_config.json"))

email = os.environ.get("SMTP_USER", "").strip()
pw_raw = os.environ.get("SMTP_PASS", "").strip()

if not email or "@" not in email:
    print("[!] SMTP_USER not set or invalid")
    sys.exit(1)

password = pw_raw.replace(" ", "")
if len(password) != 16 or not re.fullmatch(r"[a-z]{16}", password):
    print(f"[!] SMTP_PASS must be 16 lowercase letters (spaces OK), got: {password!r}")
    sys.exit(1)

config = {
    "host": "smtp.gmail.com",
    "port": 587,
    "username": email,
    "password": password,
    "from_addr": email,
    "from_name": "Recruitment Bot",
    "use_tls": True,
}

SMTP_CONFIG.parent.mkdir(parents=True, exist_ok=True)
SMTP_CONFIG.write_text(json.dumps(config, indent=2))
os.chmod(SMTP_CONFIG, 0o600)
print(f"[+] Wrote {SMTP_CONFIG} (mode 600) for {email}")

# Test SMTP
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
    sys.exit(1)