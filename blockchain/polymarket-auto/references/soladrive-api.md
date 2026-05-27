# SolaDrive Panel API Reference

## Authentication

Login via SPA at `https://control.soladrive.com/index.php?rp=/login`. Form uses JavaScript `_login()` function with CSRF token:

```html
<input type="hidden" id="token" name="token" value="...">
<input type="text" name="username" placeholder="Username">
<input type="password" name="password" placeholder="Password">
<button name="Submit" value="Login" onclick="_login();" type="button">Login</button>
```

The login button is `type="button"` with JS handler — plain form POST/curl login won't work. Must use browser automation (CloakBrowser) to click the button.

## Session Architecture

- Login sets cookies: `passone`, `passtwo` (Base64-encoded)
- VPS management uses URL token: `control.php?_v=TOKEN` — regenerated per navigation
- Token must be extracted fresh from `home.php` services table — never hardcoded

## VI (VPS ID) Extraction

The VPS ID (`vi`) is embedded in the management page's JavaScript. Must be extracted after SPA loads:

```python
# From CloakBrowser page context
vi = page.evaluate("""() => {
    var scripts = document.querySelectorAll('script');
    for (var s of scripts) {
        var t = s.textContent || '';
        if (t.indexOf('_vm_remote') > 0) {
            var m = t.match(/vi[:"'=\\s]+[:"']+([a-z0-9]{20,30})/);
            if (m) return m[1];
        }
    }
    return '';
}""")
```

VI format: 20-30 character alphanumeric string (e.g., `5413z2a4u2n2v2g584c4b4`).

## API Endpoint

**URL**: `https://control.soladrive.com/_vm_remote.php`
**Method**: POST
**Parameters**: `act`, `vi`, `opt` (optional)
**Session**: Requires authenticated cookies from browser context

## API Actions

### Status Check
```
act=getstats, vi=...
Returns: {state: "1", success: true, ...}  // 1=online, 0=offline
```

### Root Password Change
```
act=rootpassword, vi=..., opt=NEWPASSWORD
Returns: {"success":"1","updtype":null,"apistate":null} on success
Returns: {"error":"1","errorcode":"1001","msg":""} when VPS offline or wrong VI
```

### Reboot
```
act=reboot, vi=...
Returns: {"success":"1","status":"1"}
```

### KVM Root Password (offline method)
```
act=kvmrootpassword, vi=..., opt=NEWPASSWORD
Shuts down VPS, probes disk, changes shadow, reboots
```

### Boot
```
act=boot, vi=...
```

### Settings (various)
```
act=hostname, vi=..., opt=HOSTNAME
act=vncpassword, vi=..., opt=VNCPW
act=apigenerate, vi=...  (returns API key + hash)
```

## Error Codes

| Code | Meaning |
|------|---------|
| 1000 | Unknown/generic error |
| 1001 | VPS offline or VI mismatch |
| 2 | Process already initiated |
| 4 | Host unavailable |
| 7 | Root password change failed (non-Linux or bad partition) |

## Critical Finding: Password Change ≠ SSH Access

The `act=rootpassword` API **only changes `/etc/shadow`** — it does NOT modify `/etc/ssh/sshd_config`. On Ubuntu 24.04 cloud images, `PermitRootLogin` defaults to `no`. After a successful password change via the API, SSH returns "Permission denied (immediate)" because the SSH daemon rejects the connection before reaching the password prompt.

**Fix**: Requires VNC/console access to run:
```bash
sed -i 's/^#*PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config
sed -i 's/^#*PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config
systemctl restart sshd
```
