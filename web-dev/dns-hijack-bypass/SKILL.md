---
name: dns-hijack-bypass
description: Detect and bypass ISP DNS hijacking that returns fake SSL certs for valid domains. Common symptom - curl works but node:https/axios fail with SSL errors or wrong certs.
---

# DNS Hijack Bypass

## Detection

When API calls fail with SSL certificate mismatches for valid domains:

```bash
# Check if DNS is hijacked
curl -v "https://domain.com/api" 2>&1 | grep -E "(Connected to|SSL|certificate)"

# Compare with Node.js behavior
node -e "require('https').get('https://domain.com', r => console.log(r.status)).on('error', e => console.error(e.message))"
```

If `curl` connects but Node fails → DNS hijack likely.

## Root Cause

ISP resolves domain to their own IP (e.g., `210.50.76.68` → `blocked.websites.com` cert), hijacking the DNS response.

## Solution

### Option 1 - Direct IP + Host Header + SSL Bypass



```typescript
import https from 'https'
import dns from 'dns/promises'

async function fetchBypass(host: string, path: string): Promise<any> {
  const ip = await dns.lookup(host).then(r => r.address)
  
  return new Promise((resolve, reject) => {
    const req = https.request({
      hostname: ip,        // Use IP directly
      path: path,
      headers: { 'Host': host },  // Critical - set original hostname
      agent: new https.Agent({ rejectUnauthorized: false }),
    }, (res) => {
      let data = ''
      res.on('data', chunk => data += chunk)
      res.on('end', () => resolve(JSON.parse(data)))
    })
    req.on('error', reject)
    req.end()
  })
}
```

### Option 2 - curl --resolve (preferred for Cloudflare-backed APIs)

When the target domain is behind Cloudflare (common for Polymarket, many crypto APIs), use `--resolve` to force TLS to the correct IP without disabling cert verification:

```bash
# Resolve the real IP
dig @1.1.1.1 gamma-api.polymarket.com +short   # → 104.18.34.205

# Fetch with --resolve (no --insecure needed — cert validates against SNI)
curl -s --resolve "gamma-api.polymarket.com:443:104.18.34.205" \
  "https://gamma-api.polymarket.com/markets?limit=100" \
  -H "Host: gamma-api.polymarket.com" \
  -H "User-Agent: App/1.0"
```

Python equivalent (via subprocess):
```python
import subprocess, json

def curl_get(url: str, host: str, ip: str) -> dict:
    result = subprocess.run([
        "curl", "-s",
        "--resolve", f"{host}:443:{ip}",
        url,
        "-H", f"Host: {host}",
        "-H", "User-Agent: App/1.0",
        "--max-time", "15",
    ], capture_output=True, text=True, timeout=20)
    return json.loads(result.stdout)
```

**Why `--resolve` beats `--insecure`:** `--resolve` forces the connection to the correct IP while letting curl validate the real TLS certificate against the SNI hostname. `--insecure` disables all verification, which hides real MITM attacks. Use `--resolve` whenever the target is behind Cloudflare (IPs are stable).

### Option 3 - Use curl as subprocess with --insecure (last resort)

```typescript
import { exec } from 'child_process'
import { promisify } from 'util'

const execPromise = promisify(exec)

async function fetchViaCurl(url: string) {
  const { stdout } = await execPromise(
    `curl -s --insecure "${url}" --max-time 10 -H "User-Agent: App/1.0"`
  )
  return JSON.parse(stdout)
}
```

## Pitfalls

- **`fetch` (Next.js)** - Uses undici, doesn't respect `NODE_TLS_REJECT_UNAUTHORIZED`
- **`axios`** - Fails with same SSL issues as `node:https`
- **Just `rejectUnauthorized: false`** - Not enough when DNS is hijacked (connects to wrong server)
- **Partial DNS fix** - Must use IP + Host header together

## Verification

```bash
# Should return real IP, not ISP block page IP
dig @1.1.1.1 gamma-api.polymarket.com +short

# Test bypass
curl -sI --insecure -H "Host: gamma-api.polymarket.com" "https://$(dig +short @1.1.1.1 gamma-api.polymarket.com)/markets?limit=1"
```

## Python httpx/requests bypass (socket.getaddrinfo monkeypatch)

When using Python libraries that do HTTP via `httpx`, `requests`, or `urllib3` (including `py-clob-client`), the `--resolve` curl trick won't work. These libraries use `socket.getaddrinfo()` for DNS. Override it at module load:

```python
import socket

DNS_OVERRIDES = {
    "clob.polymarket.com": "104.18.34.205",
    "gamma-api.polymarket.com": "104.18.34.205",
}

_original_getaddrinfo = socket.getaddrinfo

def _patched_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    """Override DNS resolution for blocked domains."""
    if host in DNS_OVERRIDES:
        host = DNS_OVERRIDES[host]
    return _original_getaddrinfo(host, port, family, type, proto, flags)

socket.getaddrinfo = _patched_getaddrinfo
```

Apply this BEFORE importing any HTTP libraries (httpx, requests, urllib3). The monkeypatch is global — all subsequent socket operations will use the overridden IPs.

This is the equivalent of `curl --resolve` for Python HTTP clients that use the standard socket layer. Unlike `--insecure`, it preserves TLS certificate validation (the cert hostname still matches SNI).
