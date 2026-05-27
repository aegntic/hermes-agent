# SSH via Paramiko (no sshpass required)

## Install
```bash
pip install paramiko --break-system-packages
```

## Basic Connection
```python
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect("64.20.211.140", username="root", password="...", timeout=10)

stdin, stdout, stderr = client.exec_command("hostname && whoami", timeout=10)
print(stdout.read().decode())
client.close()
```

## Pexpect Alternative (Interactive Auth)

Paramiko auth failed with "Authentication failed" on SolaDrive VPS. Pexpect (via TTY-allocated SSH) revealed the real issue:

```python
import pexpect

cmd = 'ssh -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 ' \
      '-o PreferredAuthentications=password -o PubkeyAuthentication=no ' \
      '-o KbdInteractiveAuthentication=no root@64.20.211.140'

child = pexpect.spawn(cmd, encoding='utf-8', timeout=15, dimensions=(24,80))
child.expect(['password:', 'Permission denied'], timeout=15)
child.sendline('password')
# ...
```

## SSH Auth Diagnostics

### "Permission denied (immediate)" — before password prompt
- Server rejects connection at SSH handshake level
- `PermitRootLogin no` or `PasswordAuthentication no` in sshd_config
- **Not** a password issue — the password is never sent

### "Permission denied" — after password prompt
- Password prompt appears, then rejected = password is wrong
- Check SolaDrive API password change actually applied

### "Authentications that can continue: publickey,password"
- Both methods available — password auth IS enabled
- If still rejected before prompt: PAM blocking root, or Match blocks

### Exit 255 after password sent
- Server received password, closed connection
- Could be PAM restriction, `DenyUsers root`, or `Match` block

## TTY Requirements

`pexpect.spawn('ssh ...')` without `-t` flag doesn't allocate a PTY, causing:
- Password prompt hidden or not sent by server
- "No more authentication methods to try" after SSH handshake

**Always use `-tt` or `dimensions=(24,80)` in pexpect spawn** to force TTY allocation.

## Host Key Changes

After VPS reboot/reinstall:
```bash
ssh-keygen -R 64.20.211.140  # Remove old key
ssh -o StrictHostKeyChecking=accept-new ...  # Accept new key
```
