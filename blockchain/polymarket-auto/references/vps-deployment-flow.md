# VPS Deployment Flow — Polymarket Bet on Residential IP

Complete pattern for deploying and running Polymarket trading scripts on a residential VPS. Used when you have SSH credentials and need to bypass Cloudflare + geo-IP blocks.

## Prerequisites

- Residential VPS IP (not datacenter — CF blocks those)
- Python 3.10+ on VPS
- Root/sudo SSH access
- Polymarket wallet private key

## Phase 1: SSH Connection (pexpect pattern)

Paramiko password auth fails on many VPSes (Ubuntu 24.04 cloud images particularly). Use pexpect with TTY allocation:

```python
import pexpect

child = pexpect.spawn(
    'ssh -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 '
    '-o PreferredAuthentications=password '
    '-o PubkeyAuthentication=no -o KbdInteractiveAuthentication=no '
    'root@VPS_IP',
    encoding='utf-8', timeout=30, dimensions=(24, 80)
)
child.expect('password:')
child.sendline('PASSWORD')
child.expect(['#', r'\$'], timeout=10)
# Connected
```

Key options for password-only auth on headless machines:
- `-o PreferredAuthentications=password` — skip pubkey, skip keyboard-interactive
- `-o PubkeyAuthentication=no` — don't even try key files
- `-o KbdInteractiveAuthentication=no` — Ubuntu 24.04-specific: avoid MITM warning
- `-o StrictHostKeyChecking=accept-new` — don't block on new host key

## Phase 2: Install Dependencies

```bash
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-pip
pip3 install web3 py-clob-client cloakbrowser --break-system-packages -q
```

The `--break-system-packages` flag is needed on modern Ubuntu where pip refuses system installs by default.

Verify:
```bash
python3 -c 'from web3 import Web3; from cloakbrowser import launch; print("OK")'
```

## Phase 3: Script Transfer (base64, no SCP needed)

When SCP isn't available or SSH key-only access prevents file transfer:

```python
import base64

with open('script.py') as f:
    encoded = base64.b64encode(f.read().encode()).decode()

# Upload in chunks to avoid terminal buffer overflow
chunks = [encoded[i:i+4000] for i in range(0, len(encoded), 4000)]
child.sendline('cat /dev/null > /tmp/script.py.b64')
for chunk in chunks:
    child.sendline(f'echo "{chunk}" >> /tmp/script.py.b64')

child.sendline('base64 -d /tmp/script.py.b64 > /tmp/script.py')
```

## Phase 4: Run Bet Script

```bash
PYTHONPATH=/usr/local/lib/python3.11/dist-packages:/usr/local/lib/python3.13/dist-packages \
timeout 300 python3 /tmp/script.py
```

The `PYTHONPATH` ensures packages installed with `--break-system-packages` are found. The `timeout` prevents runaway processes.

## Phase 5: Verify IP Location

Before running bets, verify the VPS exits from a US IP:

```bash
curl -s httpbin.org/ip
```

Polymarket geo-blocks non-US IPs at the application level, so this must return a US IP.

## Complete Pattern

```python
import pexpect, base64

# Connect
child = pexpect.spawn(f'ssh ... root@{VPS_IP}', encoding='utf-8', timeout=30, dimensions=(24,80))
child.expect('password:')
child.sendline(VPS_PW)
child.expect(['#', r'\$'])

# Install deps (one-time)
child.sendline('DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-pip')
child.sendline('pip3 install web3 py-clob-client cloakbrowser --break-system-packages -q')

# Transfer script
encoded = base64.b64encode(script_content.encode()).decode()
chunks = [encoded[i:i+4000] for i in range(0, len(encoded), 4000)]
child.sendline('cat /dev/null > /tmp/bet.py.b64')
for c in chunks:
    child.sendline(f'echo "{c}" >> /tmp/bet.py.b64')
child.sendline('base64 -d /tmp/bet.py.b64 > /tmp/bet.py')

# Check IP
child.sendline('curl -s httpbin.org/ip')

# Run
child.sendline('PYTHONPATH=/usr/local/lib/python3.11/dist-packages timeout 300 python3 /tmp/bet.py')
```

## Pitfalls

1. **`pexpect` buffer truncation**: Output may appear empty when command output is long. Set `maxread=20000` on spawn and increase timeout. For long-running commands (CloakBrowser binary download, pip install), timeout of 60-120s per command.

2. **Base64 chunk size**: 4000 bytes per chunk works reliably across SSH. Larger chunks hit terminal buffer limits and get truncated.

3. **`--break-system-packages` required on Ubuntu 24.04**: pip refuses to install to system Python without this flag.

4. **`PYTHONPATH` may need adjustment**: Check actual dist-packages paths with `python3 -c 'import site; print(site.getsitepackages())'` if imports fail.

5. **CloakBrowser binary download on first run**: The first `launch()` call downloads ~150MB Chromium binary. Budget 60-120s for this. Subsequent runs use cached binary.
