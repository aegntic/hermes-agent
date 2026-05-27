# Exit Finder Toolchain — CF Bypass Toolkit

## The Problem

Polymarket CLOB REST API (`clob.polymarket.com`) blocks POST requests from datacenter IPs with Cloudflare Turnstile + geo-IP + ASN filtering. The DNS bypass (`--resolve` to `104.18.34.205`) solves DNS hijack but NOT the Cloudflare WAF.

## Tools

### `test-cf-challenge.py`
Tests a proxy/exit IP against all CLOB endpoints with Cloudflare challenge detection.

```bash
python3 exit-finder/test-cf-challenge.py                    # test direct connection
python3 exit-finder/test-cf-challenge.py --proxy socks5h://1.2.3.4:1080  # test via proxy
python3 exit-finder/test-cf-challenge.py --proxy http://ip:port --impersonate  # with TLS fingerprint
python3 exit-finder/test-cf-challenge.py --batch proxies.txt  # batch test
```

Tests: GET CLOB (challenge check), POST /auth, POST /order, GET gamma, TLS fingerprint analysis, response headers.

### `find-exits.sh`
Downloads 7 public proxy lists, filters US-format, tests connectivity, runs CF challenge tests.

```bash
bash exit-finder/find-exits.sh --impersonate          # full pipeline
bash exit-finder/find-exits.sh --no-impersonate       # faster, less stealth
bash exit-finder/find-exits.sh --fast                 # max speed, no impersonation
bash exit-finder/find-exits.sh --batch-size 10        # more parallel
```

### `onchain_submit.py`
Bypasses CLOB REST API entirely by submitting signed orders directly via Polygon RPC.

```bash
python3 exit-finder/onchain_submit.py \
    --condition-id 0xABC... \
    --outcome YES \
    --price 0.55 \
    --size 10 \
    --private-key 0x... \
    --submit
```

## Strategies (Ranked)

1. **On-chain submission** — build + sign order with SDK, submit via Polygon RPC to CLOB contract. Bypasses CF completely. Requires token IDs from CLOB REST GET (works from residential IP).

2. **CloakBrowser CF bypass** — real Chromium with C++ patches passes Turnstile. From US residential IP, both POST /auth and POST /order work.

3. **curl-impersonate** — mimics Chrome's TLS/HTTP2 fingerprint. Works for GET but Turnstile challenges remain on POST.

4. **Paid residential proxy** — BrightData, SmartProxy, IPRoyal. $15-50/mo for sticky US residential IPs.

5. **Free public proxies** — universally poisoned. Every IP on free lists is already flagged by CF.

## Key Lessons

- DNS bypass (`--resolve`) only solves DNS hijack, not Cloudflare WAF
- Free proxy lists are worthless — every IP is fingerprinted
- CTF on-chain position scanning (0-5150 tested) finds nothing — collection IDs are keccak256 hashes
- CLOB REST GET endpoints work from residential IPs; POST needs CloakBrowser or on-chain bypass
- Always derive contract addresses from `py_clob_client.config.get_contract_config(137)`, never hardcode
