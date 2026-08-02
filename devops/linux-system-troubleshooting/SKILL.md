---
name: linux-system-troubleshooting
title: Linux System Troubleshooting
description: Systematic diagnosis and remediation of ENOSPC-related issues on Linux, with emphasis on differentiating disk-space failures from inotify exhaustion, Btrfs metadata pressure, systemd service noise, and exFAT filesystem corruption.
triggers:
  - "Fix ENOSPC errors"
  - "Disk full but space available"
  - "No space left on device despite free space"
  - "inotify watch failures"
  - "Systemd service restart loops generating ENOSPC"
  - "/dev/uinput permission denied"
  - "Btrfs metadata full"
  - "Investigate storage-related system errors"
  - "mkdir: Cannot allocate memory on external drive"
  - "exFAT filesystem corruption"
  - "Cannot allocate memory despite free space"
  - "External drive failing with ENOMEM"
spawns: []
---

# Linux System Troubleshooting

## When to Use

When the user reports `ENOSPC`, "No space left on device", or service failures that look like storage issues, but `df -h` shows free space. The real cause is often inotify exhaustion, Btrfs metadata pressure, **exFAT filesystem metadata corruption**, or broken systemd services generating watch noise.

## Systematic Triage

1. **Check actual disk space first**
   - `df -h / /home /tmp`
   - `btrfs filesystem usage /` (if Btrfs)
   - If Data > 90% used, that's the real problem.

2. **Check inotify and watch limits**
   - `cat /proc/sys/fs/inotify/max_user_watches` (default 524288)
   - If services are failing with "No space left on device" while creating watches, this is the cap, not disk.

3. **Identify real ENOSPC sources**
   - `journalctl --since "24 hours ago" --no-pager | grep -iE "enospc|no space left|inotify|btrfs"`
   - Systemd services spamming these are usually the cause of inotify exhaustion. Disk-related ENOSPC will show the actual failing process.

4. **Check Btrfs metadata**
   - `btrfs filesystem df /`
   - Metadata,DUP at >85% is a real risk even if Data has room.

5. **Find the offending service(s)**
   - `journalctl --user | grep "No space left on device"`
   - `systemctl --user list-units --type=service --state=running`
   - Services that crash on startup and restart in loops will consume watches aggressively.

## Fix Patterns

### Inotify Exhaustion / Service Noise
- **Never disable the service blindly** — first confirm it has a real start failure.
- If the service is non-critical and crashing on startup due to a persistent issue (e.g., missing device node, expired credential), **disable it** to stop the watch churn:
  ```bash
  systemctl --user stop <service>.service
  systemctl --user disable <service>.service
  systemctl --user daemon-reload
  ```
- If the service is critical: fix the underlying start failure first.

### /dev/uinput Permission Fixes
- `/dev/uinput` is typically `crw------- root root`.
- The `input` group usually exists; user must be in it: `getent group input`
- Create `/etc/udev/rules.d/99-uinput.rules` with:
  ```
  KERNEL=="uinput", MODE="0660", GROUP="input"
  ```
- Apply: `sudo cp /home/ae/.config/udev/rules.d/99-uinput.rules /etc/udev/rules.d/99-uinput.rules && sudo udevadm control --reload-rules && sudo udevadm trigger --type=devices --attr-match=subsystem=input`
- User must be in the `input` group: `sudo usermod -aG input $USER` (logout/reboot to apply).

### Reducing Systemd Impact
- Add `WatchdogSec=30` and `LimitNOFILE=4096` to service unit to cap watch/resource churn.
- Add `RestartSec=5` to avoid restart storms.

### exFAT filesystem corruption
- Symptom: `mkdir`, `cp`, or write operations fail with "Cannot allocate memory" on an exFAT mount, while `df` shows free space.
- This is **not** actual memory exhaustion — it is the kernel exFAT driver returning `-ENOMEM` when it cannot allocate metadata structures due to a corrupted allocation bitmap.
- Diagnostic:
  ```bash
  findmnt -T <failing_path>
  mount | grep <failing_path>
  # Look for 'type exfat'
  ```
- Fix paths:
  - If the drive is expendable or backed up: **reformat** — this is faster and more reliable than `fsck.exfat` on badly damaged volumes.
  - If data must be preserved: unmount, then run `fsck.exfat -y /dev/<dev>`.
  - If `fsck.exfat` reports "backup boot region is also corrupted", reformat is the only real option — the filesystem has no valid metadata left to repair from.
- Pitfall: `df` showing free space is **not** proof the filesystem is healthy on exFAT. A volume can report plenty of free clusters while its metadata structures are too corrupt to allocate new files.

## Pitfalls

- **`df` shows free space but ENOSPC persists** → look at inotify watches, Btrfs metadata, **or exFAT corruption**.
- **`mkdir: Cannot allocate memory` on an external/removable drive** → likely exFAT metadata corruption, not actual memory pressure. Confirm with `df -T <path>` and `mount | grep <path>`.
- **Blind reboots don't fix inotify issues** — watch counts reset, but the crashing service will reclaim watches on restart loop.
- **Disabling a service without diagnosing the crash** may hide the real issue; always confirm the crash reason before masking.
- **Btrfs metadata reserve is small and can fill up** — `btrfs balance` may be needed if metadata is truly full, not inotify.
- **Leading with fsck on an unknown removable drive is wrong** — when the user needs fast space relief, start with local cache/IPC cleanup (~/.cache, Downloads, node_modules, etc.) before touching filesystems. Only escalate to fsck/reformat once safe local options are exhausted.

## References

- `references/enospc-triage.md` — detailed decision tree for ENOSPC differentiation
