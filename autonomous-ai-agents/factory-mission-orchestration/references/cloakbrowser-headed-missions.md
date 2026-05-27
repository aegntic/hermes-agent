# CloakBrowser + Tilix Headed Missions

When a Factory mission requires real headed browser auth (Google Pro, NotebookLM, Gemini):

## Required Flags (Ubuntu + Wayland + AppArmor)
```bash
--no-sandbox
--ozone-platform=x11
--disable-gpu
```

## Browser Binary
`/home/ae/.cloakbrowser/chromium-146.0.7680.177.4/chrome`

## Profile (persistent Google cookies)
`/home/ae/.local/share/notebooklm-mcp/chrome_profile`

## Launch Pattern (visible Tilix pane)
```bash
tilix --new-process -e "bash -c '
/home/ae/.cloakbrowser/chromium-146.0.7680.177.4/chrome \
  --user-data-dir=/home/ae/.local/share/notebooklm-mcp/chrome_profile \
  --no-first-run --no-default-browser-check \
  --no-sandbox --ozone-platform=x11 --disable-gpu \
  https://notebooklm.google.com
'"
```

## Mission.md Instruction
Explicitly tell the droid: "Use CloakBrowser binary with the flags and profile above. Do not use the default Chromium."

## Why this pattern
- Background droid missions produce no visible browser.
- Direct `droid exec` in current terminal hides the headed window.
- Tilix pane + explicit binary gives the user live visual confirmation of sign-in state.
