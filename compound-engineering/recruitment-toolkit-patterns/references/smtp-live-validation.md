# SMTP Live Validation Setup

## Prerequisites

- Gmail account with **2-Step Verification enabled**
- App Password created: https://myaccount.google.com/apppasswords
- Name the App Password "recruit-engine"

## Setup via Environment Variables

```bash
export SMTP_USER="your@gmail.com"
export SMTP_PASS="xxxx xxxx xxxx xxxx"  # 16 chars, spaces OK
./recruit-agent init
```

## What `init` Does

1. Writes `tools/recruit_engine/smtp_config.json` (mode 600):
```json
{
  "host": "smtp.gmail.com",
  "port": 587,
  "username": "your@gmail.com",
  "password": "xxxxxxxxxxxxxxxx",
  "from_addr": "your@gmail.com",
  "from_name": "Recruitment Bot",
  "use_tls": true
}
```

2. Tests SMTP connection (STARTTLS, login)
3. Runs `recruit crm init` to create `recruit.db`

## Test File

`tools/recruit_engine/tests/integration/test_live_send_smtp.py` — 4 tests:

| Test | Assertion |
|------|-----------|
| `test_live_send_success_delivers_and_marks_sent` | status=sent, sent_at non-null, outreach_sent audit event |
| `test_live_send_failure_marks_failed_with_error` | status=failed, error non-empty, outreach_send_failed audit event |
| `test_live_send_emits_audit_event_for_outcome` | exactly one outcome audit row (sent or failed) |
| `test_live_send_outreach_direct_success` | send_outreach() returns sent=True, status=sent |

Run:
```bash
cd /home/ae/AE/06_Kali/tools/recruit_engine
RECRUIT_SMTP_CONFIG_PATH=/home/ae/AE/06_Kali/tools/recruit_engine/smtp_config.json \
uv run pytest tests/integration/test_live_send_smtp.py -v
```

## Config Path Resolution

`recruit.config.get_smtp_config_path()` checks:
1. `RECRUIT_SMTP_CONFIG_PATH` env var
2. `smtp_config.json` in CWD

The test suite uses `RECRUIT_SMTP_CONFIG_PATH` to isolate its temp DB from the live config.

## Gmail App Password Notes

- Must be 16 lowercase letters (spaces ignored)
- Only works with 2FA enabled
- One-time creation — if revoked, create new
- Store in `smtp_config.json` which is gitignored