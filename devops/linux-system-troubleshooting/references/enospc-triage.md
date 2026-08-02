# ENOSPC Decision Tree

## Step 1 — Is it actually disk space?

`df -h / /home /tmp`
`btrfs filesystem usage /`

If `df` shows plenty of free space but errors persist, it's not disk ENOSPC.

## Step 2 — Is it inotify watch exhaustion?

`cat /proc/sys/fs/inotify/max_user_watches` (default 524288)

Symptoms:
- "No space left on device" from systemd unit watch creation
- Multiple services failing simultaneously with identical "inotify watch" errors
- `journalctl --user | grep "No space left on device"` shows systemd, not application crashes

## Step 3 — Is it Btrfs metadata pressure?

`btrfs filesystem df /`

If `Metadata,DUP` is > 85%, that needs `btrfs balance` — but only if confirmed. Do not run balance speculatively.

## Step 4 — Which service is generating the watch churn?

`journalctl --user | grep "No space left on device"`
`systemctl --user list-units --type=service --state=running`

Crashthen-restart services with:
- Start-up permission issues (e.g., `/dev/uinput: Permission denied`)
- Expired credentials
- Missing binaries

These generate `ENOSPC` by exhausting watches, not storage.

## Step 5 — Fix path decision

| Issue | Symptom | Fix |
|-------|---------|-----|
| True disk full | `df` >95% | Free space, extend disk |
| Inotify cap hit | Watch ENOSPC messages | Raise `/proc/sys/fs/inotify/max_user_watches` if needed, but stopping the churn is the real fix |
| Service crash loop | Repeated same error with restart | Fix root cause or disable |
| Missing device node | `Permission denied` on `/dev/...` | udev rules, group membership |
| Btrfs metadata full | `Metadata,DUP` > 85% | `btrfs balance start -dusage=5 /`, delayed in non-sessions |

## Quick Checks

```bash
# Watch count
find /proc/*/fd -lname 'anon_inode:inotify' 2>/dev/null | wc -l

# Systemd watch failures
journalctl --since "4 hours ago" --no-pager | grep -E "inotify|ENOSPC|No space left"
```
