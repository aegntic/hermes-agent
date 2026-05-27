# DNS Hijack Bypass — Python Level

## Problem

Australian ISP (ACMA) hijacks DNS for Polymarket domains, returning fake SSL certificates
that break httpx-based SDKs like py-clob-client. Curl's `--resolve` flag works but isn't
usable from Python HTTP libraries.

## Solution: monkeypatch socket.getaddrinfo

Override DNS resolution at the process level so ALL Python HTTP clients (httpx, urllib,
requests) resolve to the correct Cloudflare IPs:

```python
import socket

DNS_OVERRIDES = {
    "clob.polymarket.com": "104.18.34.205",
    "gamma-api.polymarket.com": "104.18.34.205",
}

_original_getaddrinfo = socket.getaddrinfo

def _patched_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    if host in DNS_OVERRIDES:
        host = DNS_OVERRIDES[host]
    return _original_getaddrinfo(host, port, family, type, proto, flags)

socket.getaddrinfo = _patched_getaddrinfo
```

Place this BEFORE any httpx/urllib imports — it must patch before the first socket call.

## Current IPs (verify with `dig @1.1.1.1 +short`)

```
gamma-api.polymarket.com → 104.18.34.205, 172.64.153.51
clob.polymarket.com      → 104.18.34.205, 172.64.153.51
```

## Note

This only fixes DNS hijack (fake certs). It does NOT bypass Polymarket's geoblock
— the order endpoint checks source IP, not DNS resolution. For geoblock, see
`references/geoblock-workarounds.md`.

## Docker containers

Inside Docker, the `extra_hosts` docker-compose option can achieve the same:

```yaml
services:
  sports:
    extra_hosts:
      - "clob.polymarket.com:104.18.34.205"
      - "gamma-api.polymarket.com:104.18.34.205"
```

Use BOTH the monkeypatch (for Python-level) AND extra_hosts (for curl-based fetches
in swarm_agent.py's `fetch_markets()`).
