# PEP 668 — Installing Packages in Externally Managed Python

## Problem
Modern Debian/Ubuntu systems use PEP 668 which marks system Python as "externally managed." Running `pip install` globally is blocked.

## Error
```
error: externally-managed-environment
× This environment is externally managed
╰─> To install Python packages system-wide, try apt install python3-xyz
```

## Fix
Use the Hermes Agent venv instead of system Python:

```bash
# Activate the Hermes venv
source ~/.hermes/hermes-agent/venv/bin/activate

# Install packages within the venv
pip install edge-tts Pillow google-api-python-client google-auth-oauthlib requests
```

## Applied In This Session
Installed these packages for the documentary pipeline:
- `edge-tts` — text-to-speech voiceover generation
- `Pillow` — image/visual generation
- `google-api-python-client` — YouTube Data API
- `google-auth-oauthlib` — OAuth2 flow for Google
- `requests` — HTTP calls to xAI API

## Date
2026-05-09