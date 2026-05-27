# SOCKS5 Proxy Patching for py-clob-client

The trade_executor routes CLOB API calls through a SOCKS5 proxy while leaving web3 RPC calls direct. The key challenge: py-clob-client's httpx client is created as a module-level singleton BEFORE we can configure it.

## The Pattern

```python
# Must happen BEFORE py_clob_client imports
CLOB_PROXY_URL = os.environ.get("CLOB_PROXY_URL", "")

# After py_clob_client import, replace its httpx client:
if CLOB_PROXY_URL:
    from py_clob_client.http_helpers import helpers
    import httpx
    helpers._http_client = httpx.Client(proxy=CLOB_PROXY_URL, timeout=60)
```

## Why Not HTTPS_PROXY Env Var?

Setting `HTTPS_PROXY` globally breaks `web3.py`'s RPC calls. web3 uses the `requests` library internally, which needs `PySocks` for SOCKS5 support. Even with PySocks installed, routing all traffic through Tor/proxy adds latency and complexity.

## URL Encoding

SOCKS5 proxy URLs with special characters in credentials need encoding:

```python
import urllib.parse
user = 'user-sphdmeawa7-country-us'
pw = 'uv7PyQjYdyOm1t1=a1'  # '=' must be encoded
proxy = f"socks5h://{urllib.parse.quote(user)}:{urllib.parse.quote(pw)}@isp.decodo.com:10004"
```

## socks5 vs socks5h

- `socks5://` — DNS resolution happens LOCALLY (affected by ACMA hijack)
- `socks5h://` — DNS resolution happens at PROXY (US, clean DNS)

**Always use `socks5h://`** when behind ACMA DNS hijack. The host machine resolves clob.polymarket.com to the ACMA hijack IP; the proxy in the US resolves correctly.

## Dependencies

```
socksio==1.0.0    # httpx SOCKS5 support
PySocks==1.7.1    # requests SOCKS5 support (needed if using HTTPS_PROXY global)
```

## Docker Networking

When running Tor on the host, Docker containers access it via the Docker bridge:
```
CLOB_PROXY_URL=socks5://172.17.0.1:9060
```

Host Tor must bind to `0.0.0.0` (not `127.0.0.1`): `tor --SocksPort 0.0.0.0:9060`

Tor Docker image (`dperson/torproxy`) often fails to bootstrap due to ISP blocking of directory authorities.
