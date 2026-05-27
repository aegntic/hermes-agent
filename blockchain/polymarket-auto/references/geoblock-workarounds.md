# Polymarket Geoblock — Five-Layer IP + Bot Filtering

Polymarket's CLOB API (`clob.polymarket.com`, `gamma-api.polymarket.com`) uses **five independent filtering layers** before order submission is allowed. All five must pass.

## Layer 1: Geo-IP
- **Error**: `403 {"error": "Trading restricted in your region"}`
- **Check**: Source IP must geolocate to United States
- **Bypass**: Residential proxy, VPN with US endpoint
- **DNS bypass alone insufficient**: Even if you reach the real Cloudflare IP via `--resolve`, Cloudflare still sees your source IP via the TCP connection

## Layer 2: Datacenter/Cloud IP
- **Error**: 403 (body may differ from Layer 1, but proxy code often hides it)
- **Check**: IP must NOT be from known cloud/datacenter ASN ranges
- **Blocked**: Render (216.24.57.x, Oregon), Cloudflare Workers (AU edge), Vercel, AWS, GCP, Azure, Hetzner, Leaseweb, DigitalOcean
- **These pass auth/market-data GETs but fail POST /order**

## Layer 3: Proxy/VPN IP Reputation
- **Error**: `400 {"error": "order_version_mismatch"}` (misleading — this is what Tor exits return)
- **Check**: IP must NOT be on proxy/VPN/Tor blacklists
- **Blocked**: Tor exit nodes (all), Decodo 198.145.80.x range (Comcast NY, flagged as proxy pool), all known free proxy ranges
- **Note**: Even real residential IPs get flagged if the range is associated with a proxy service

## Layer 4: Cloudflare Turnstile (JS Challenge)
- **What happens**: POST `/auth` and POST `/order` serve a Turnstile JS challenge before accepting the request
- **Effect**: Raw curl/httpx requests without JS execution capability receive 403 with challenge HTML
- **Bypass**: Must either (a) solve the challenge programmatically via a browser engine, or (b) extract and replay a valid `cf_clearance` cookie + `cf_challenge` token from a real browser session

## Layer 5: TLS / HTTP Fingerprint (JA3/JA4)
- **What happens**: Cloudflare fingerprints the TLS handshake (cipher suite order, extensions, elliptic curves) and HTTP/2 negotiation
- **Effect**: Vanilla curl and many HTTP libraries have a recognizable non-browser fingerprint that can trigger additional scrutiny or outright blocking
- **Bypass**: Use `curl-impersonate` or Python `curl_cffi` to mimic Chrome/Firefox/Safari TLS fingerprint exactly

## Failed Approaches (Updated May 2026)

| Approach | Layer 1 (Geo) | Layer 2 (DC) | Layer 3 (Rep) | Layer 4 (Turnstile) | Layer 5 (TLS) | Result |
|----------|:---:|:---:|:---:|:---:|:---:|--------|
| Direct (AU ISP) | ❌ | - | - | - | - | Geoblock |
| DNS bypass only | ❌ | - | - | - | - | Geoblock + SSL err |
| Cloudflare Worker (AU edge) | ❌ | - | - | - | - | Runs on AU edge, geoblocked |
| Render proxy (Oregon) | ✓ | ❌ | - | - | - | DC IP blocked |
| WebShare (Leaseweb `31.56.x`) | ✓ | ❌ | - | - | - | DC IP blocked |
| Tor exit nodes | ✓ | ✓ | ❌ | - | - | version_mismatch |
| Decodo residential (`198.145.80.x`) | ✓ | ✓ | ❌ | - | - | Range flagged as proxy |
| Free proxy lists | varies | varies | ❌ | - | - | All flagged or dead |
| curl (vanilla, US VPS) | ✓ | ✓ | ✓ | ❌ | ❌ | Turnstile blocks POST |
| curl-impersonate + US VPS | ✓ | ✓ | ✓ | ✓ | ✓ | **WORKS** (if IP clean) |
| On-chain submission (fillOrder) | ✓ | ✓ | ✓ | ✓ | ✓ | **WORKS** — bypasses REST entirely |

## Cloudflare Bot Management Evidence
- `cf-ray` header in responses (e.g., `9fa1bd050895265b-BOS` = Boston edge)
- `__cf_bm` cookie set on GET requests
- Even with valid `__cf_bm` cookie, POST /order still returns geoblock or challenge

## Working Paths (Ranked)

1. **On-chain submission** — Build signed orders with `py-clob-client` SDK, submit via Polygon RPC directly (CLOB contract `0xC5d563...`). Completely bypasses all 5 layers. See `exit-finder/onchain_submit.py` and `exit-finder/STRATEGY.md`.
2. **US VPS + curl-impersonate** — Clean residential IP + Chrome TLS fingerprint + Turnstile solve for initial auth session. See `exit-finder/test-cf-challenge.py` and `references/cf-challenge-bypass.md`.
3. **Paid residential proxy** — BrightData, SmartProxy, IPRoyal with sticky US sessions. Expect $15-50/mo. Must still handle Turnstile on first request.