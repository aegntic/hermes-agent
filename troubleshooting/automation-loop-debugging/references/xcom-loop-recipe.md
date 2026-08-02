# Recipe: Stopping an X.com posting loop

## Incident

Chrome kept opening `https://x.com/compose/post` with the compose field text "Self-modification absurdity". Killing Chrome only caused it to reopen because a Hermes shell snapshot was actively relaunching it.

## Root cause

A Hermes `terminal()` invocation had left a `/tmp/hermes-snap-<id>.sh` shell active. Its command line was:

```
bash -c 'source /tmp/hermes-snap-254f702e4e3f.sh ... ;
  eval "killall -9 chrome 2>/dev/null; sleep 2; google-chrome ... https://x.com/compose/post"'
```

The parent bash process survived and respawned Chrome whenever the children died.

## Commands used

1. Find the parent

```bash
ps -o pid,ppid,cmd -u ae | grep hermes-snap
pgrep -af 'x.com/compose/post|chrome-tweet|hermes-snap'
```

2. Kill the parent and children

```bash
kill -9 2902008
pkill -9 -f 'chrome.*chrome-tweet'
pkill -9 -f 'x.com/compose/post'
pkill -9 -f 'post_tweet'
```

3. Remove the snapshot script and experimental files

```bash
rm -f /tmp/hermes-snap-254f702e4e3f.sh /tmp/hermes-cwd-254f702e4e3f.txt
rm -f /home/ae/post_tweet*.py
```

4. Verify

```bash
ps aux | grep -iE 'chrome-tweet|x.com/compose|post_tweet|hermes-snap' | grep -v grep | wc -l
# 0
```

## Lesson

When a browser process respawns immediately, look for the Hermes parent shell and the snapshot script first, not cron or user services.
