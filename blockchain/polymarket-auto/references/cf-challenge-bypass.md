# Cloudflare Turnstile & Bot Challenge Bypass for Polymarket CLOB

## The Problem

Polymarket's POST endpoints (`/auth`, `/order`) are protected by Cloudflare Turnstile challenges and five-layer IP filtering. Standard curl or httpx requests return 403 with an HTML challenge page instead of reaching the application.

## Solution 1: On-Chain Submission (Recommended — Bypass CF Entirely)

The most reliable approach: **never hit the CLOB REST API for order submission**.

```
Signed Order Flow:
1. Fetch market data (GET — no CF challenge) → get token IDs
2. Build OrderArgs locally with py-clob-client SDK
3. Sign order locally (EIP-712)
4. Submit via `fillOrder()` on Polygon RPC (CLOB contract)
```

See `exit-finder/onchain_submit.py` for the complete implementation.

**Pros**: Zero Cloudflare interaction after initial market data fetch. Works from any IP.
**Cons**: Need one-time CLOB API access to get credentials and token IDs. Can't do order book operations (cancel/modify) without CF-aware session.

## Solution 2: curl-impersonate + Residential US IP

### Install curl-impersonate

```bash
# Option A: Static binary (recommended)
wget https://github.com/lwthiker/curl-impersonate/releases/latest/download/curl-impersonate-chrome-stable-linux-x86_64.tar.gz
tar xzf curl-impersonate-chrome-stable-linux-x86_64.tar.gz
sudo mv curl-impersonate-chrome /usr/local/bin/

# Option B: Build from source
git clone https://github.com/lwthiker/curl-impersonate.git
cd curl-impersonate
./build.sh chrome  # or ff, safari, edge
```

### Python Alternative: curl_cffi

```bash
pip install curl_cffi
```

```python
import curl_cffi

# curl_cffi automatically handles TLS impersonation
resp = curl_cffi.request(
    "POST",
    "https://clob.polymarket.com/auth",
    json={"address": "0x..."},
    impersonate="chrome120",
    proxies={"https": "http://user:pass@us-proxy:port"},
    verify=False,
)
```

### Auth Flow with curl-impersonate

```bash
# Step 1: GET the challenge page to receive Turnstile cookies
curl-impersonate chrome120 \
  --resolve "clob.polymarket.com:443:104.18.34.205" \
  -c cookies.txt \
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
  "https://clob.polymarket.com/"

# Step 2: POST /auth with cookies (CF sees browser-like fingerprint)
curl-impersonate chrome120 \
  --resolve "clob.polymarket.com:443:104.18.34.205" \
  -b cookies.txt -c cookies.txt \
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
  -H "Content-Type: application/json" \
  -d '{"address":"0xYOUR_WALLET"}' \
  "https://clob.polymarket.com/auth"

# Step 3: Extract JWT from response, use for /order
# The auth response contains a JWT token for subsequent requests
```

## Solution 3: Cloudflare Tunnel from US VPS

```bash
# On a US VPS, create a Cloudflare Tunnel
ssh us-vps
cloudflared tunnel create polymarket-tunnel
cloudflared tunnel route dns polymarket-tunnel api.yourdomain.com
cloudflared tunnel run --url https://clob.polymarket.com polymarket-tunnel

# This makes requests appear to come from Cloudflare's network
# NOT from AU or datacenter IPs
```

**Note**: Free Cloudflare Tunnel plan does NOT allow region pinning. The tunnel may still route through non-US edges. Paid plan ($20/mo) allows region locking.

## Solution 4: CloakBrowser — Stealth Browser (✓ RECOMMENDED)

CloakBrowser is a Chromium fork with 49 source-level C++ patches for anti-detection. It's a drop-in Playwright replacement that passes Cloudflare Turnstile, reCAPTCHA v3 (0.9 score), and FingerprintJS natively — no separate challenge solving needed.

```bash
pip install cloakbrowser
bun add cloakbrowser
```

```python
from cloakbrowser import launch, ProxySettings

# Any IP works — residential, datacenter, VPS. CF sees a real Chrome user.
browser = launch(headless=True, humanize=True,
                 proxy=ProxySettings(server="socks5://vps:1080"))
page = browser.new_page()

# Navigate — Turnstile auto-solves (CF sees real Chrome at C++ level)
page.goto("https://clob.polymarket.com/auth")

# All fetch() calls from the same page context share the CF clearance
data = page.evaluate("""
    async () => {
        const r = await fetch('https://clob.polymarket.com/auth', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({address: '0x...'})
        });
        return await r.json();
    }
""")
```

**Key advantage over regular Playwright**: CloakBrowser's C++ patches modify canvas, WebGL, audio, fonts, GPU, screen, WebRTC, network timing, automation signals, and CDP input behavior. Regular Playwright/undetected-chromedriver can still be detected by Cloudflare's managed challenge. CloakBrowser passes natively.

See `cloakbet.py` and `test_cloak_browser_cf.py` in the project root for complete Polymarket trading examples.

## Solution 5: Legacy Playwright Browser Automation

For full Turnstile solving:

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    
    # Navigate to CLOB auth page — Turnstile auto-solves
    page.goto("https://clob.polymarket.com/auth", wait_until="networkidle")
    
    # Extract cookies after challenge completes
    cookies = page.context.cookies()
    
    # Use cookies for API requests
    # ...
```

## Solution 5: Tor + US Entry Guard

Tor with a US-based entry guard can work but is unreliable:
```bash
# Configure Tor to prefer US entry nodes
# In torrc:
EntryNodes {us} StrictNodes 1

# Then use SOCKS5 proxy
curl --socks5-hostname 127.0.0.1:9050 \
  --resolve "clob.polymarket.com:443:104.18.34.205" \
  -H "Host: clob.polymarket.com" \
  "https://clob.polymarket.com/auth"
```

**Note**: Most Tor exits are flagged (Layer 3). US entry nodes help but don't guarantee a clean exit IP.

## Testing Your Setup

Use `test-cf-challenge.py` to verify any approach works:

```bash
# Test a proxy
python3 exit-finder/test-cf-challenge.py --proxy http://ip:port --impersonate

# Batch test proxy list
bash exit-finder/batch_test.sh proxies.txt 4
```

## TLS Fingerprint Details

Cloudflare checks these TLS parameters (JA3 fingerprint):

| Parameter | Browser Value | curl Default | curl-impersonate |
|-----------|--------------|-------------|-----------------|
| Cipher suites | 48 TLS suites | ~3 suites | Full browser set |
| Extensions | 20+ extensions | ~10 | Full browser set |
| EC curves | X25519, P-256 | Often limited | Full set |
| HTTP/2 SETTINGS | Browser pattern | Different | Matches browser |

The difference between "vanilla curl" and "Chrome impersonation" is detectable by Cloudflare's ML model. This is why `--impersonate` matters even from a clean IP.