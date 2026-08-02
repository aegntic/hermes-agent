# uinput and noisy user services

## What happened

`capslock-stt.service` repeatedly failed because `/dev/uinput` was `0600 root:root`. Each failed startup triggered a systemd restart, and the restart churn added control/memory inotify watches until systemd started reporting `No space left on device`.

The key signal: the system still had free disk space, but `capslock-stt` was tied to ENOSPC errors from inotify watch descriptor allocation.

## Verified permissions state

- `~/.config/udev/rules.d/99-uinput.rules` exists
- group lookup showed `input:x:994:ae`
- actual device state: `/dev/uinput` is `0600 root:root`

So the group exists with the user in it, but the rule was not applied system-wide. Fully applying the rule requires placing it under `/etc/udev/rules.d/` and reloading udev.

## Verification commands

```bash
getfacl /dev/uinput
ls -la /dev/uinput
udevadm info --query=path --name /dev/uinput
```

The device must show `GROUP=input` and at least `660`/`600` group-writable before re-enabling `capslock-stt`.

## Rule template

Create `/home/ae/.config/udev/rules.d/99-uinput.rules`:

```
KERNEL=="uinput", MODE="0660", GROUP="input"
```

Copy to system-wide:

```bash
sudo install -m 644 /home/ae/.config/udev/rules.d/99-uinput.rules \
  /etc/udev/rules.d/99-uinput.rules
sudo udevadm control --reload-rules
sudo udevadm trigger --type=devices --attr-match=subsystem=input
```

## Lesson

When a service complains about ENOSPC and the disk is not full, inspect its dependencies first. A permission failure can turn one service into a noisy watch-spam generator for all other user workloads.
