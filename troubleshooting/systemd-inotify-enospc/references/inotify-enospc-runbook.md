# inotify ENOSPC runbook

## Triage order

1. Check disk space. If full, that is the real bug.
2. Check `cat /proc/sys/fs/inotify/max_user_watches`.
3. Search user journal for repeated ENOSPC/inotify/invalid_grant entries.
4. Identify which unit is restarting or failing.

## Capture evidence

```bash
df -h /
journalctl --user --since "6 hours ago" --no-pager \
  | grep -iE "enospc|inotify|invalid_grant|no space left" \
  | tail -40
journalctl --user -u capslock-stt --since "6 hours ago" --no-pager
systemctl --user status capslock-stt com.conductor.bridge --no-pager
```

## Escalation path

- Permissions / device access → fix udev/service before touching kernel tuning.
- Real watch exhaustion → increase `fs.inotify.max_user_watches`
- Partial failure with expired third-party API key → replace the key and re-test the exact same request; validate before rerunning a broad fix loop.
- If evidence is contradictory, stop and re-test the smallest reproducible path instead of stacking more remediation changes.
