#!/usr/bin/env bash
set -euo pipefail
PROFILE="${2:-default}"
CONTAINER="${3:-obsidian}"
echo "[ENOSPC-Checker] profile=${PROFILE} container=${CONTAINER}"
df -h / || true
printf 'Inotify watches: '; cat /proc/sys/fs/inotify/max_user_watches
printf 'Inotify instances: '; cat /proc/sys/fs/inotify/max_user_instances
echo
echo "[journalctl --user | grep -iE 'enospc|inotify']"
journalctl --user --since "6 hours ago" --no-pager \
  | grep -iE "enospc|inotify|no space left|invalid_grant" \
  | tail -40 || true
echo
echo "[recent unit failures of interest]"
for unit in capslock-stt com.conductor.bridge; do
  echo "--- ${unit}.service ---"
  journalctl --user -u "${unit}.service" --since "6 hours ago" --no-pager \
    | tail -20 || true
  echo
  echo "--- ${unit}.service status ---"
  systemctl --user status "${unit}.service" --no-pager 2>/dev/null | sed -n '1,15p' || true
  echo
done
echo "--- uinput device ---"
ls -la /dev/uinput 2>/dev/null || true
echo
echo "--- udev rule present ---"
if [ -f /etc/udev/rules.d/99-uinput.rules ]; then
  echo "/etc/udev/rules.d/99-uinput.rules:"
  cat /etc/udev/rules.d/99-uinput.rules
elif [ -f "${HOME}/.config/udev/rules.d/99-uinput.rules" ]; then
  echo "${HOME}/.config/udev/rules.d/99-uinput.rules:"
  cat "${HOME}/.config/udev/rules.d/99-uinput.rules"
else
  echo "no 99-uinput.rules found"
fi
echo
echo "[done]${PROFILE}:${CONTAINER}:${HOSTNAME}"
