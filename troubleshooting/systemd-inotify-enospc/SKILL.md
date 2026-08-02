---
name: systemd-inotify-enospc
title: systemd-inotify-enospc
description: Diagnose and fix ENOSPC errors from systemd user-service inotify watch exhaustion, not disk-full conditions.
---

## Symptom

Systemd user services fail with:
- `Failed to add control inotify watch descriptor for control group ...`
- `Failed to add memory inotify watch descriptor for control group ...`
- `No space left on device`

## Fast triage

```bash
df -h /
cat /proc/sys/fs/inotify/max_user_watches
journalctl --user --since "1 hour ago" | grep -iE "enospc|inotify" | tail -40
journalctl --user -u capslock-stt --since "1 hour ago" --no-pager | tail -40
```

If disk is not full and errors specifically mention `inotify watch descriptor`, the cause is the inotify watch limit.

## Identify the noisy source first

Before raising the system limit, look for one service that is restarting and generating the bulk of the watch churn. Typical signals:

- Repeated `Failed to add control/memory inotify watch descriptor` tied to one unit
- Rapid service restart loops
- Permission or device-access errors in the same unit (e.g. `capslock-stt` failing on `/dev/uinput`)

Diagnose:

```bash
journalctl --user -u <unit> --since "1 hour ago" --no-pager | tail -50
systemctl --user status <unit> --no-pager
```

## Fix order

1. Turn off or fix the offending noisy service first.
2. Then raise the watch limit if needed.
3. Restart the user session/services.

### Stopping an offending unit

```bash
systemctl --user stop <unit>.service
systemctl --user disable <unit>.service
systemctl --user daemon-reload
```

### Raising the watch limit

```bash
sudo sysctl fs.inotify.max_user_watches=1048576
echo "fs.inotify.max_user_watches=1048576" | sudo tee -a /etc/sysctl.d/99-inotify.conf
sudo sysctl --system
```

Restart affected user services or the user session afterward.

## Known noisy service: `capslock-stt`

`capslock-stt.service` is a common culprit on systems where `/dev/uinput` is `0600 root:root`. The service fails startup, restarts, and floods systemd/inotify with ENOSPC messages.

Durable fix is to make `/dev/uinput` accessible to the standard `input` group (`MODE="0660", GROUP="input"`) via a udev rule, not by running the service as root.

### udev rule

Create `/etc/udev/rules.d/99-uinput.rules`:

```udev
KERNEL=="uinput", MODE="0660", GROUP="input"
```

Reload:

```bash
sudo udevadm control --reload-rules
sudo udevadm trigger --type=devices --attr-match=subsystem=input
```

### systemd hardening for noisy services

If a user service is prone to startup churn, harden it rather than leaving it on a default restart loop:

```ini
[Service]
RestartSec=3
WatchdogSec=30
LimitNOFILE=4096
LimitNPROC=256
```

## Pitfalls

- Not a disk-full condition; trimming logs/cache will not fix it.
- The bottleneck is `max_user_watches`, not `max_user_instances`.
- Heavy browser/file-watcher profiles (Obsidian, IDEs, dev servers) usually expose this.
- A single restart-looping service can generate enough watch churn to hit the cap even if the rest of the desktop is healthy.
- Fix the offending service before or alongside raising the limit; otherwise the noise can return after a reboot.
- Prefer fixing device/service access to silencing the noisy service. Disabling the service is a stopgap if the device cannot be made accessible in the current session.

## References

- `references/inotify-enospc-runbook.md`
- `references/uinput-and-noisy-services.md`
