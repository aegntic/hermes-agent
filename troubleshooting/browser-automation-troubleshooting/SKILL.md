---
name: browser-automation-troubleshooting
description: Diagnose and stop runaway browser automation (Chrome/Firefox) that is opening tabs or sites unexpectedly. Distinguishes cron jobs, systemd services, ad-hoc scripts, and interactive experiments.
trigger: User reports browser tabs/sites opening automatically, rogue Chrome processes, or unexpected x.com/social/automation pages appearing.
category: troubleshooting
---

# Browser Automation Troubleshooting

Use this skill when the user reports that a browser (usually Chrome) is opening tabs or navigating to sites such as `x.com/compose/post`, social media dashboards, or automation targets on its own.

## Common Causes

1. **Hermes cron jobs** — scheduled jobs that launch browser automation.
2. **System/user crontab** — `crontab -l`, `crontab -e`.
3. **systemd user timers/services** — `systemctl --user list-timers`, `list-units --type=service`.
4. **Ad-hoc scripts left behind** — `post_tweet_*.py`, `*_bot.py`, browser-control experiments in `~` or `/tmp`.
5. **Lingering tmux/screen/terminal sessions** running a loop.
6. **Desktop automation tools** — `computer_use`, `browser_*`, `playwright`, `selenium`, `puppeteer`.

## Diagnostic Steps

### 0. Check whether the browser is actually "yours"

A process that *looks* like a normal Chrome instance may be a separate browser launched by an automation tool. Look for:

- `--remote-debugging-port=<port>` — controlled by CDP/Playwright/Selenium.
- `--user-data-dir=/tmp/...` or any temp profile — spawned ad-hoc, not the user's real profile.
- Command-line URL pointing to an automation target (e.g. `https://x.com/clawreform`).
- A renderer using `--disable-gpu-compositing` or other headless/CI flags.

If any of these are present, the window you see is being puppeteered. Treat it as automation output, not a browser bug.

### 1. Find browser processes with target URLs

```bash
ps aux --sort=-%cpu | grep -E 'chrome|firefox' | head -50
```

Look for:

- `--remote-debugging-port=9222` or similar — indicates CDP/Playwright/Selenium control.
- `--user-data-dir=/tmp/chrome-tweet` or other temp profile — often from a script.
- A URL on the command line, e.g. `https://x.com/compose/post`.

### 2. Find the script/process that launched the browser

Get the parent PID:

```bash
ps -o pid,ppid,cmd -p <PID>
pstree -p <PID>
```

If the parent is a shell or Python process, inspect its command line:

```bash
cat /proc/<PID>/cmdline | tr '\0' ' '
ls -la /proc/<PID>/cwd
```

### 3. Check automation schedules

Hermes cron:

```bash
hermes cron list
# or via tool
cronjob action=list
```

System/user crontab:

```bash
crontab -l
sudo crontab -l
```

Systemd user timers and services:

```bash
systemctl --user list-timers --all
systemctl --user list-units --type=service --state=running
```

### 4. Search for automation scripts on disk

Common names and locations:

```bash
find ~ -maxdepth 3 -type f \( -name '*tweet*' -o -name '*bot*.py' -o -name '*automation*.py' -o -name '*browser*.py' \)
ls /tmp | grep -iE 'chrome|tweet|bot|automation'
```

Also check `~/.local/bin`, `~/bin`, `~/AE` project directories, and any `scripts/` folders.

## Cleanup

### Kill rogue browser instances

Target the specific profile or URL pattern to avoid killing the user's normal browser:

```bash
pkill -f 'chrome.*x.com/compose/post'
pkill -f 'chrome.*chrome-tweet'
```

If needed, kill by exact PID:

```bash
kill -9 <PID>
```

### Remove ad-hoc scripts

After confirming what a script does, delete it:

```bash
rm -f /home/ae/post_tweet_v*.py
```

### Stop/disable scheduled jobs

Hermes cron:

```bash
hermes cron remove <job-id>
# or via tool
cronjob action=remove job_id=<id>
```

Systemd user service:

```bash
systemctl --user stop <service>
systemctl --user disable <service>
```

## Pitfalls

- **Do not assume cron.** Many browser-automation experiments are launched by one-off scripts, not cron jobs. Always check `ps` first.
- **Do not kill all Chrome.** The user may have a real browsing session open. Target by `--user-data-dir` or URL command-line argument.
- **Remote debugging ports can be reused.** A script that crashes may leave a Chrome instance behind; the next script attaches to the same port and appears to "work" while actually controlling a stale page.
- **Scripts may be versioned.** Check for `v2`, `v3`, `v8`, etc. suffixes when cleaning up.

## Verification

After cleanup, confirm no new processes respawn:

```bash
ps aux | grep -iE 'x.com|tweet' | grep -v grep
```

and check that the launching script/service is gone.

## References

- `references/rogue-x-compose-case.md` — ad-hoc `post_tweet_v*.py` scripts opening `x.com/compose/post` via CDP.
- `references/hermes-gateway-spawned-chrome.md` — Hermes gateway spawning a Chrome instance with `--remote-debugging-port=9222` and a temp profile, appearing to the user as a glitching browser.
- `references/hermes-gateway-spawned-chrome-self-modification.md` — browser shows "self-modification"-style glitches because Hermes gateway is puppeteering a Chrome instance launched with a temp profile.
