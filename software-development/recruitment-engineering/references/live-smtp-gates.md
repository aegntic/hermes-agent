# Live SMTP Validation Gates (VAL-OUT-011, 012, 015)

## Overview
Three assertions blocked on throwaway Gmail `smtp_config.json`:
- **VAL-OUT-011**: Send success delivers over real SMTP
- **VAL-OUT-012**: Send failure path sets status=failed
- **VAL-OUT-015**: Send emits exactly one outcome audit event

## Test Suite
Location: `tools/recruit_engine/tests/integration/test_live_send_smtp.py`

### Precondition: smtp_config.json
```json
{
  "host": "smtp.gmail.com",
  "port": 587,
  "username": "throwaway@gmail.com",
  "password": "xxxxxxxxxxxxxxxx",  // 16-char App Password
  "from_addr": "throwaway@gmail.com",
  "from_name": "Recruitment Bot",
  "use_tls": true
}
```
- Must be in CWD or `RECRUIT_SMTP_CONFIG_PATH` env var
- Tests skip cleanly when missing (not fail)

### Running Tests
```bash
cd tools/recruit_engine
RECRUIT_SMTP_CONFIG_PATH=/path/to/smtp_config.json uv run pytest tests/integration/test_live_send_smtp.py -v
```

## Test Details

### VAL-OUT-011: `test_live_send_success_delivers_and_marks_sent`
```python
# 1. Create draft (to_addr = throwaway mailbox for self-send)
oid = _make_draft(session, template_name="hiring_manager_pitch")

# 2. Send with confirmation
result = runner.invoke(app, ["send", "--outreach", str(oid), "--confirm"], input="y\n")

# 3. Assertions
assert result.exit_code == 0
assert "Sent outreach" in result.output

# DB state
row = conn.execute("SELECT status, sent_at, error FROM outreach_log WHERE id=?", (oid,)).fetchone()
assert row["status"] == "sent"
assert row["sent_at"] is not None
assert row["error"] is None

# Audit event
audit = conn.execute("SELECT * FROM activity_log WHERE event='outreach_sent' AND entity_id=?", (oid,)).fetchall()
assert len(audit) == 1
```

### VAL-OUT-012: `test_live_send_failure_marks_failed_with_error`
```python
# Inject bad credentials via monkeypatch
bad_config = {
    "host": live["host"],
    "port": live["port"],
    "username": live["username"],
    "password": "0000000000000000",  # invalid
    "from_addr": live["from_addr"],
    "from_name": live["from_name"],
    "use_tls": True,
}
monkeypatch.setenv("RECRUIT_SMTP_CONFIG_PATH", str(bad_path))

# Send with bad creds
result = runner.invoke(app, ["send", "--outreach", str(oid), "--confirm"], input="y\n")

# Assertions
assert result.exit_code != 0

# DB state
row = conn.execute("SELECT status, sent_at, error FROM outreach_log WHERE id=?", (oid,)).fetchall()
assert row["status"] == "failed"
assert row["sent_at"] is None
assert row["error"]  # non-empty
assert any(tok in row["error"].lower() for tok in ("smtp", "auth", "fail", "credential"))

# Audit event
audit = conn.execute("SELECT * FROM activity_log WHERE event='outreach_send_failed' AND entity_id=?", (oid,)).fetchall()
assert len(audit) == 1
```

### VAL-OUT-015: `test_live_send_emits_audit_event_for_outcome`
```python
# Same as success test, but tighter assertion:
outcomes = conn.execute("SELECT event FROM activity_log WHERE entity_type='outreach_log' AND entity_id=? AND event IN ('outreach_sent','outreach_send_failed')", (oid,)).fetchall()
assert len(outcomes) == 1
assert outcomes[0]["event"] == "outreach_sent"
assert outcomes[0]["ts"] is not None
```

### VAL-OUT-015 (Programmatic): `test_live_send_outreach_direct_success`
```python
result = send_outreach(
    session,
    outreach_id=oid,
    confirm_flag=True,
    dry_run_flag=False,
    confirm_fn=lambda a, s: "y",
)
assert result.sent is True
assert result.status == "sent"
assert result.outreach_id == oid

draft = session.get(OutreachLog, oid)
assert draft.status == "sent"
assert draft.sent_at is not None
assert draft.error is None
```

## SMTP Config Schema (Pydantic)
```python
class SMTPConfig(BaseModel):
    host: str
    port: int = 587
    username: str
    password: str
    from_addr: str          # REQUIRED (not from_name)
    from_name: str | None = None
    use_tls: bool = True
```

## Creating Throwaway Gmail + App Password
```bash
# 1. Create throwaway Gmail (or use existing)
# 2. Enable 2FA on that account (required for App Passwords)
# 3. Go to https://myaccount.google.com/security → App passwords
# 4. Create app password named "recruit-engine"
# 5. Copy 16-char password (format: xxxx xxxx xxxx xxxx)

# 6. Write config
export SMTP_USER="throwaway@gmail.com"
export SMTP_PASS="xxxx xxxx xxxx xxxx"
python3 scripts/write_smtp_config.py
```

## Common Failures
| Error | Cause |
|-------|-------|
| `535 Username and Password not accepted` | 2FA not enabled, or wrong password, or wrong account |
| `534 WebLoginRequired` | Google wants browser login first; or App Password created on different account |
| `ValidationError: from_addr` | Missing `from_addr` in smtp_config.json (only `from_name` present) |

## CI Integration
```yaml
# Only runs when SMTP config provided
- name: Live SMTP tests
  if: env.RECRUIT_SMTP_CONFIG_PATH != ''
  run: |
    RECRUIT_SMTP_CONFIG_PATH=$RECRUIT_SMTP_CONFIG_PATH \
    uv run pytest tests/integration/test_live_send_smtp.py -v
```