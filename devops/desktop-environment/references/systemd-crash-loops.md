# Case: Service crash loop looked like Chrome closing by itself

Session: 2026-07-01

## Symptom

User reports "Chrome browser closing by itself all the time." No Chrome process is actually running; the only browser process in the journal is Brave, and a user service is restarting every 3s.

## Environment

- Ubuntu 25.10, GNOME
- `com.conductor.bridge.service` loaded, state `activating`, with `Restart=always` and `RestartSec=3`
- `com.conductor.bridge.service` exec: `/home/ae/.conductor/bin/conductor-bridge daemon`
- `voicemode-kokoro.service` also failing with `status=3/NOTIMPLEMENTED`

## Diagnostic commands used

```bash
systemctl --user list-units --type=service --all | grep -iE 'fail|restarting|activating'
journalctl --user -n 300 --no-pager | grep -iE 'chrome|chromium|exit|fail' | tail -50
cat ~/.config/systemd/user/com.conductor.bridge.service
systemctl --user show com.conductor.bridge.service -p MainPID -p Result -p ActiveState
```

## Key observation

`com.conductor.bridge.service` is in an `activating`/`auto-restart` loop, not reaching `active`. The bridge is likely a browser-automation helper (conductor-oss depends on Puppeteer/Browsers). When it crashes, it can take down or refuse the browser context it manages, making the browser appear to close on its own.

## Fix path

1. Confirm root cause by running the daemon directly and reading its stderr.
2. Stop the restart storm temporarily:
   ```bash
   systemctl --user mask --now com.conductor.bridge.service
   ```
3. Fix the daemon or its environment, then unmask/restart:
   ```bash
   systemctl --user unmask com.conductor.bridge.service
   systemctl --user restart com.conductor.bridge.service
   ```
4. Harden the unit once it starts cleanly:
   - Change `Restart=always` to `Restart=on-failure`
   - Add a longer `RestartSec=` (e.g. 10s)
   - Add `RestartPreventExitStatus=1 127`

## Lesson

When a desktop app "closes by itself," always check systemd user services for tight crash loops. A failing automation bridge can look exactly like a browser bug.
