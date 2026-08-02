# Hermes Gateway Spawned Chrome — "Self-Modification" Glitch

## Symptom

Chrome window appears to glitch, pages reload or change by themselves, and the user sees phrases like "self-modification..." in the browser. Chrome processes keep respawning after being killed.

## Root Cause

The Hermes gateway process (`hermes_cli.main gateway run`) spawns a Chrome instance with a temporary profile and a remote-debugging port:

```
/opt/google/chrome/chrome --remote-debugging-port=9222 --user-data-dir=/tmp/x_chrome_profile2 ... https://x.com/clawreform
```

A shell script wrapper sources `/tmp/hermes-snap-<id>.sh` and launches `google-chrome-stable` with that temp profile. The browser is being puppeteered by Hermes browser automation tools, so pages appear to "modify themselves."

## Diagnosis

1. List Chrome processes and look for temp profiles or automation URLs:
   ```bash
   ps aux | grep -E 'chrome|chromium' | grep -v grep
   ```

2. Identify the parent launcher:
   ```bash
   ps -o pid,ppid,cmd -p <chrome-pid>
   ```

3. If the parent is a bash process sourcing `/tmp/hermes-snap-*.sh`, it's Hermes-driven.

## Stop and Prevent

1. Kill the specific Chrome profile (do not kill all Chrome):
   ```bash
   pkill -9 -f 'x_chrome_profile2'
   pkill -9 -f 'remote-debugging-port=9222'
   ```

2. Find and remove the Hermes shell snapshot if the process keeps respawning:
   ```bash
   rm -f /tmp/hermes-snap-<id>.sh /tmp/hermes-cwd-<id>.txt
   ```

3. If a systemd service is also restarting (e.g. `com.conductor.bridge.service`), stop and disable it:
   ```bash
   systemctl --user stop com.conductor.bridge.service
   systemctl --user disable com.conductor.bridge.service
   ```

## Distinguishing from Other Causes

- **Extension glitch**: Chrome launched by the user, not via `--remote-debugging-port`, profile path is `~/.config/google-chrome`.
- **Runaway cron/script**: Look at `hermes cron list`, `crontab -l`, `systemctl --user list-units`.
- **Broken bridge service**: `com.conductor.bridge.service` exits with "Saved bridge pairing is invalid or expired" and restarts every few seconds.
