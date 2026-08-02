---
name: desktop-environment
description: GNOME desktop diagnostics, launcher creation, window manager troubleshooting, extension overrides, and Linux desktop API probing. Use when the user asks about app menu launchers, tray icons, window focus issues, Tilix/terminal problems, GNOME settings, or tiling assistant conflicts.
version: 1.0.0
tags: [gnome, desktop, linux, tilix, gsettings, desktop-file, window-manager]
---

# Desktop Environment

Class-level skill for Linux desktop (GNOME primary) diagnostics and fix workflows.

## References

- `references/tiling-assistant.md` — documented quirk of `move-pointer-focus-enabled` overriding GNOME focus-mode when disabled.

## Scope

- `.desktop` launcher creation for CLI apps
- Window focus, raise, and click-activation failures
- GNOME Shell extension conflicts (especially Tiling Assistant)
- gsettings/dconf introspection for WM behavior
- Desktop file registration and icon placement

## Launcher Creation

When asked for an app menu launcher:
1. Install icon to `~/.local/share/icons/hicolor/scalable/apps/<name>.svg`
2. Write `.desktop` file to `~/.local/share/applications/<name>.desktop`
3. `chmod +x` the `.desktop`
4. Run `update-desktop-database ~/.local/share/applications` or log out/in

Key `.desktop` fields: `Exec`, `Path`, `Icon`, `StartupWMClass`, `Terminal`, `Categories`.

**Note:** Hermes ships `hermes desktop` as the Electron GUI launcher. Do NOT confuse with tray icons.

## Focus / Click-Activation Failures

### Diagnostic ladder

1. Confirm session type:
   ```bash
   echo $XDG_SESSION_TYPE
   ```
   Wayland vs X11 changes tooling (`xprop`, `xdotool`). On Wayland, some GNOME Shell keys may be absent from gsettings even when dconf still enforces values.

2. Check GNOME focus mode:
   ```bash
   gsettings get org.gnome.desktop.wm.preferences focus-mode
   ```
   Expected: `'click'` for normal click-to-focus.

3. Check Tiling Assistant (or similar) overrides:
   ```bash
   dconf dump /org/gnome/shell/extensions/tiling-assistant
   ```
   Key quirk: `move-pointer-focus-enabled=false` disables click-to-focus globally even when tiling mode is off.

4. Check for multiple conflicting tiling/placement extensions:
   ```bash
   gnome-extensions list --enabled | grep -E 'tiling|gTile|auto-move|native-window|forge|ding'
   ```
   On GNOME 49+ Wayland, having more than one tiling/placement extension enabled can break focus globally, not just for tiled windows. The stable fix is to keep one tiling manager (prefer Ubuntu’s `tiling-assistant@ubuntu.com`).

5. Inspect windows from GNOME Shell:
   ```bash
   gdbus call --session --dest org.gnome.Shell \
     --object-path /org/gnome/Shell \
     --method org.gnome.Shell.Eval \
     "global.get_window_actors().map(a => a.meta_window).filter(w => w.get_wm_class()?.includes('tilix') || w.get_title()?.includes('Tilix')).map(w => ({id: w.get_id(), title: w.get_title(), focused: w.is_focused(), mapped: w.is_mapped(), modal: w.is_modal(), above: w.is_above(), fullscreen: w.is_fullscreen(), state: w.get_state(), workspace: w.get_workspace()?.get_number()})).join('\\\\n')"
   ```
   If empty result, the app has no mapped GNOME Shell window (possible quake-mode state or Xwayland isolation).

6. List client windows:
   ```bash
   xprop -root | grep '^_NET_CLIENT_LIST'
   ```
   Under Wayland, this may be incomplete.

### Known fix patterns

- **Tiling Assistant click-to-focus:** `dconf reset -f /org/gnome/shell/extensions/tiling-assistant/` (or enable specific keys if present). Stale keys on Wayland can survive even when gsettings claims the key doesn’t exist.
- **Conflicting tiling extensions:** disable extras:
  ```bash
  gnome-extensions disable gTile@vibou
  gnome-extensions disable native-window-placement@gnome-shell-extensions.gcampax.github.com
  gnome-extensions disable auto-move-windows@gnome-shell-extensions.gcampax.github.com
  ```
- **After gsettings/dconf changes:** restart shell via `Alt+F2 → r → Enter` (X11) or log out/in (Wayland).

- **Tilix click-to-activate on Wayland:** if clicking the dock/app icon does nothing, use a wrapper that first tries focus, then quake, then forces a new process:
  ```bash
  cat > ~/.local/bin/tilix-launcher <<'EOF'
  #!/usr/bin/env bash
  if pgrep -x tilix >/dev/null 2>&1; then
    tilix --focus-window 2>/dev/null || tilix --quake 2>/dev/null || true
    sleep 0.3
    if ! xdotool search --class tilix >/dev/null 2>&1; then
      tilix --new-process
    fi
  else
    tilix --new-process
  fi
  EOF
  chmod +x ~/.local/bin/tilix-launcher
  ```
  Then set `Exec=tilix-launcher` in the `.desktop` file.

- **Quake mode window:** `tilix --quake` toggles visibility independently of normal window management.

## Extension Settings Introspection

```bash
dconf dump / | grep -iE '<extension-name>|focus|tiling|click'
```

Filter for installed extensions:
```bash
gnome-extensions list
```

### User input device access (`uinput`)
### Symptom
`capslock-stt` or other Python evdev `UInput` services fail with `"/dev/uinput" cannot be opened for writing` and restart-spam systemd `ENOSPC` inotify errors.

### Fix pattern
1. Drop in a user workspace udev rule:
   ```
   KERNEL=="uinput", MODE="0660", GROUP="input"
   ```
   Save to `~/.config/udev/rules.d/99-uinput.rules`.
2. Ensure the user is in the target group:
   ```bash
   sudo usermod -aG input ae
   ```
   Log out/in or start a new session for group refresh.
3. Harden the affected `systemd --user` service to reduce restart noise:
   ```ini
   [Service]
   WatchdogSec=30
   LimitNOFILE=4096
   LimitNPROC=256
   ```
4. Restart the service:
   ```bash
   systemctl --user daemon-reload
   systemctl --user restart <service>
   ```

### Pitfalls
- Non-root sessions cannot write `/etc/udev/rules.d/`; prefer `~/.config/udev/rules.d/` here.
- Group changes require a session refresh; `newgrp input` is insufficient for systemd --user.

## Pitfalls

- `tilix --quake` creates a window unrelated to normal WM list behavior until toggled.
- Under Wayland, `xdotool`/`xprop` only see Xwayland windows. GNOME-native tools (gdbus) are more reliable.
- `WM_CLASS` from `xprop` may differ from the `.desktop` file's `StartupWMClass`; use `gdbus` Shell Eval above for canonical values.
- System-wide `/usr/share/applications/*.desktop` should not be edited directly. Override in `~/.local/share/applications/`.

## GNOME Terminal → Tilix Profile Migration

Migrating GNOME Terminal profiles (`/org/gnome/terminal/legacy/profiles:/`) to Tilix requires preserving the existing Tilix profile list and writing new profile directories with correctly formatted GVariant values.

### Workflow

1. Dump GNOME profiles:
   ```bash
   dconf dump /org/gnome/terminal/legacy/profiles:/ > /tmp/gnome-profiles.dump
   ```
2. Read Tilix current state:
   ```bash
   dconf read /com/gexperts/Tilix/profiles/list
   ```
3. Convert each GNOME profile to Tilix keys and write under a new UUID:
   - `visible-name`
   - colors: `background-color`, `foreground-color`, `cursor-background-color`, `cursor-foreground-color`, `highlight-background-color`, `highlight-foreground-color`, `bold-color`
   - `palette` → GVariant `as` array, not nested string array
   - flags → booleans (`true`/`false` without quotes)
   - skip `font` if `use-system-font = true`
   - if `use-theme-colors = true`, omit explicit color values
4. Append new UUIDs to the existing list; never replace the list with an empty array.
5. Verify with:
   ```bash
   dconf dump /com/gexperts/Tilix/profiles/ | grep visible-name
   ```

### Preferred method when `gio.Settings` is unavailable

On systems where `com.gexperts.Tilix` schema is not resolvable by `Gio.Settings` (path / Kiosk mismatches), use raw `dconf` with properly escaped strings.

Formatting rules:
- Scalar strings: `dconf write '/com/gexperts/Tilix/profiles/.../key' "'value'"` (single quotes inside are escaped as `\'`)
- Scalars booleans/enums: unquoted (`true`, `false`, `on`)
- Array `palette`: `['#000000', '#ff0000', ...]` with inner strings quoted

### Pitfalls

- **Doubled quoting:** Inspect the raw dump for `visible-name="'name'"` after an incomplete escape pass. Normalize by stripping outer quotes explicitly before re-quoting once.
- **List wipe:** Accidentally writing `@as []` to `profiles-list` deletes all Tilix profiles. If this happens, restore from a recent dump or regenerate from existing profiles directories.
- **`Gio.Settings` schema not found:** “Settings schema ‘com.gexperts.Tilix’ is not installed” does not mean the package is missing — it means the session’s schema path differs. Fall back to raw `dconf read/write` rather than installing extra packages.
- **Palette array format:** `dconf` rejects nested brackets. Use `['a','b','c']`, not `[['a','b','c']]`.
- Under Wayland, `xdotool`/`xprop` only see Xwayland windows. GNOME-native tools (gdbus) are more reliable.
- `WM_CLASS` from `xprop` may differ from the `.desktop` file's `StartupWMClass`; use `gdbus` Shell Eval above for canonical values.
- System-wide `/usr/share/applications/*.desktop` should not be edited directly. Override in `~/.local/share/applications/`.

## GNOME Custom Keybindings Workflow

Use this for adding or modifying global `org.gnome.settings-daemon.plugins.media-keys` custom bindings.

### Proven pattern

1. Write binding fields by schema path:
   ```bash
   BASE=/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/<name>/
   gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$BASE name '<Label>'
   gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$BASE command '<cmd>'
   gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$BASE binding '<Accel>'
   ```

2. Add path to list, **not** by `sed 's/]*$/...'`. A robust Python rewrite avoids bracket-quoting breakage:
   ```python
   import subprocess, re
   BASE='/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/<name>/'
   current=subprocess.check_output(['gsettings','get','org.gnome.settings-daemon.plugins.media-keys','custom-keybindings'], text=True)
   if BASE not in current:
       new=current.strip().rstrip(']') + ", '"+BASE+"']"
       subprocess.run(['gsettings','set','org.gnome.settings-daemon.plugins.media-keys','custom-keybindings', new], check=True)
   ```

3. Verify fields and list membership, then test the shortcut in the target window.

### Pitfalls

- Pre-create the schema path before registering it in `custom-keybindings`; gsettings returns “No such schema” if the subpath hasn’t been written.
- Binding `<Super>o` is a common target; check for conflicts when a global shortcut doesn’t register visually.
- On Wayland, GNOME Shell writes may require logout/login or settings refresh to appear uniformly.

## Service Crash Loops Disrupting Desktop Apps / Browsers

A repeatedly failing systemd user service can kill browser windows or automation contexts even if the browser itself looks healthy.

### Diagnostic ladder

1. List active user services and their restart state:
   ```bash
   systemctl --user list-units --type=service --all | grep -iE 'fail|restarting|activating'
   ```
2. Follow recent user-journal errors:
   ```bash
   journalctl --user -n 200 -p 3 --no-pager | tail -40
   ```
3. Inspect the failing service file and its main PID:
   ```bash
   cat ~/.config/systemd/user/<service>.service
   systemctl --user show <service>.service -p MainPID -p Result -p Restart -p ActiveState
   ```
4. If the service uses `Restart=always` with a short `RestartSec`, a failing daemon can spam restarts and trigger GNOME/Shell side effects. Temporarily mask it to confirm the symptom:
   ```bash
   systemctl --user mask --now <service>.service
   ```
   Unmask once root cause is found:
   ```bash
   systemctl --user unmask <service>.service
   ```

### Common causes

- `ExecStart` binary missing, crashing on startup, or exiting with a non-zero code.
- Missing environment variables or `PATH` entries.
- Resource limits (`MemoryLimit`, `CPUQuota`) being exceeded.
- A daemon using Puppeteer/Playwright that kills the browser process tree on its own crash.

### Fix patterns

- **Do not leave `Restart=always`/`RestartSec=3` on a broken service** — it drowns the journal and can destabilize dependent GUI processes.
- Replace `Restart=always` with `Restart=on-failure` and a sensible `RestartSec` once the service is expected to start successfully.
- Add `RestartPreventExitStatus=1 127` if missing-binary or configuration errors should not be retried forever.
- For browser-automation bridges, ensure the browser process is launched as a separate cgroup (e.g. via `systemd-run --user --scope`) so a bridge crash does not take down the browser.
- After masking/stopping, restart the browser and verify the symptom disappears.

### Pitfalls

- A service that manages or launches a browser can make the browser *appear* to close by itself; check journald before blaming Chrome/Chromium/Brave itself.
- `Restart=always` with no rate limit can hide the original crash reason under hundreds of identical restart lines.
- User service files in `~/.config/systemd/user/` can shadow system units; verify which file is loaded with:
  ```bash
  systemctl --user show <service>.service -p FragmentPath
  ```

## Support Files

- `references/tiling-assistant.md` — documented quirk of `move-pointer-focus-enabled` overriding GNOME focus-mode when disabled.
- `references/systemd-crash-loops.md` — case study of a failing `com.conductor.bridge.service` restart loop being mistaken for Chrome closing by itself.
- `references/npm-link-alias-management.md` — npm link + shell alias pattern for making local packages globally available with custom names while avoiding binary conflicts.
