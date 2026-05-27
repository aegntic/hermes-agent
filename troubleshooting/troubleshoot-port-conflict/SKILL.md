---
name: troubleshoot-port-conflict
description: Diagnose and resolve port conflicts on Linux — especially from systemd user services that respawn
tags: [linux, systemd, networking, troubleshooting]
---

# Troubleshoot Port Conflicts on Linux

## Trigger

When a service fails to bind a port and the owning process isn't found via `ps aux`.

## Steps

### 1. Identify what's using the port

```bash
ss -tlnp | grep <PORT>     # Listeners with process info
fuser <PORT>/tcp            # Show PID using port
lsof -i :<PORT>             # Alternative
```

### 2. Check systemd user services (often missed)

Systemd user services don't show up with regular `ps aux` filtering and respawn automatically.

```bash
# List all user services
systemctl --user list-units --type=service

# Check status of specific service
systemctl --user status <service-name>

# Stop and fully disable (prevents respawn)
systemctl --user disable --now <service-name>

# If disabled but still running, check dependent units
systemctl --user list-unit-files | grep <service>
```

### 3. Check for respawn loops

```bash
systemctl --user status | head -20
# Look for: "auto-restart", "respawning", "failed" units
```

### 4. Verify port is free before restarting

```bash
ss -tlnp | grep <PORT>
# Should return empty after stopping
```

## Key Gotchas

- `kill <pid>` alone may not stop a systemd service if it has `Restart=always`
- Always use `systemctl --user disable --now <service>` to fully stop + prevent respawn
- Systemd user services are children of `systemd --user` (PPid 1 or descendant of user session)
- Check `cat /proc/<PID>/status | grep PPid` to find parent systemd process
- User services persist across reboots if enabled

## Verification

After stopping the conflicting service:
1. Port is free: `ss -tlnp | grep <PORT>` returns nothing
2. Target service starts and binds correctly
3. Service survives a `systemctl --user daemon-reload`
