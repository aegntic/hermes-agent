---
name: automation-loop-debugging
category: troubleshooting
description: Stop runaway automation loops where a process keeps relaunching itself, especially browser automation spawned by Hermes-managed shell snapshots.
triggers:
  - Browser tabs keep reappearing after being killed
  - Chrome/Playwright process respawns immediately
  - Hermes session left a shell loop running that opens URLs or runs scripts
  - post_tweet or similar experimental scripts are stuck in a loop
---

# Automation Loop Debugging

A process is runaway when killing its children is not enough — the parent launcher immediately recreates them.

## 1. Identify the launcher

Look for the parent that outlives its children and respawns them.

```bash
ps -o pid,ppid,cmd -u $(whoami) | grep -E 'hermes-snap|chrome-tweet|x.com|post_tweet'
pgrep -af 'x.com/compose|chrome-tweet|hermes-snap|post_tweet'
```

Hermes runs commands through snapshot scripts at /tmp/hermes-snap-<id>.sh. A runaway loop usually shows a single bash -c process whose command line includes source /tmp/hermes-snap-... plus the relaunch command.

## 2. Kill the parent first

Killing children before the parent is futile; the parent respawns them.

```bash
# Get the PID of the hermes-snap bash parent from the output above, then:
kill -9 <parent_pid>
```

Then clear the children.

```bash
pkill -9 -f 'chrome.*chrome-tweet'
pkill -9 -f 'x.com/compose/post'
pkill -9 -f 'post_tweet'
```

## 3. Remove the snapshot script

The parent shell sources its command from /tmp/hermes-snap-<id>.sh. Deleting it prevents the same session from respawning the same command.

```bash
rm -f /tmp/hermes-snap-<id>.sh /tmp/hermes-cwd-<id>.txt
```

Replace <id> with the snapshot ID shown in the parent process command line.

## 4. Remove the trigger files

Experimental scripts left in ~ can be re-executed by later commands or other sessions. Delete them and confirm nothing remains.

```bash
rm -f /home/$(whoami)/post_tweet*.py
find /home/$(whoami) -maxdepth 3 -name 'post_tweet*.py'
```

## 5. Verify

```bash
ps aux | grep -iE 'chrome-tweet|x.com/compose|post_tweet|hermes-snap' | grep -v grep
```

Count should be zero. If not, repeat from step 1 and capture the new parent PID.

## Common causes

- A terminal() command launched Chrome directly and the Hermes shell snapshot is still alive, re-running the command when the tool polls or retries.
- An experimental post_tweet_*.py or browser script was invoked, failed, and was retried by the calling session.
- A background Hermes process is still executing a command that kills and relaunches Chrome in a loop.

## Pitfalls

- Do not pkill chrome alone — if the launcher is still alive, it will just restart Chrome.
- Do not delete scripts without killing the parent first — the parent may already have the script contents in its command line or be mid-execution.
- Check /tmp/hermes-snap-*.sh files exist before assuming the loop is cron-based; Hermes-managed shell commands use these snapshots, not necessarily cron.

## References

- references/xcom-loop-recipe.md — concrete command transcript from a real incident
