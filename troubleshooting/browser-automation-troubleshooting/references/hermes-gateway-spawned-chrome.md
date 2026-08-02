# Case: Chrome window "glitching" with self-modification messages

## Symptoms

User reports Chrome/Chromium closing by itself and showing "self-modification..." messages. The browser appears to glitch while the user is interacting with it.

## Diagnosis

`ps aux` revealed a Chrome instance that looked like a normal browser but was launched with automation flags:

```
/usr/bin/bash -lic set +m; google-chrome-stable \
  --remote-debugging-port=9222 \
  --no-first-run \
  --no-default-browser-check \
  --disable-gpu \
  --disable-software-rasterizer \
  --window-size=1280,900 \
  --user-data-dir=/tmp/x_chrome_profile2 \
  --profile-directory=Default \
  "https://x.com/clawreform"
```

Key tells:
- `--remote-debugging-port=9222` — CDP/automation control.
- `--user-data-dir=/tmp/x_chrome_profile2` — temp profile, not the user's real Chrome profile.
- Command-line URL: `https://x.com/clawreform`.

## Root Cause

The Hermes gateway process (`hermes_cli.main gateway run`) spawned the Chrome instance. The "self-modification" visual was the automation tooling driving the page. There was also a separate `com.conductor.bridge.service` in a rapid restart loop, which added noise but was not the visual-glitch source.

## Resolution

1. Identify the automation-spawned Chrome by profile:

   ```bash
   ps aux | grep -E 'x_chrome_profile2|remote-debugging-port=9222'
   ```

2. Confirm its parent (Hermes gateway in this case):

   ```bash
   ps -o pid,ppid,cmd -p <chrome-pid>
   ```

3. Kill the automation Chrome specifically:

   ```bash
   pkill -9 -f 'x_chrome_profile2'
   ```

4. Stop the unrelated rapid-restart service (Conductor bridge) if present:

   ```bash
   systemctl --user stop com.conductor.bridge.service
   systemctl --user disable com.conductor.bridge.service
   ```

## Lesson

When a browser window behaves strangely, verify whether it is the user's own browser or a tool-controlled one by checking for `--remote-debugging-port`, temp `--user-data-dir`, and automation command-line flags. Target the kill by profile or port to avoid disrupting the user's real browser.
