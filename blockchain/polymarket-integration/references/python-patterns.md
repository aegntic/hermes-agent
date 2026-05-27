# Polymarket Integration — Python Patterns

Patterns tested and verified in session 2026-05-08 (stealth wallet hunter pipeline).

---

## 1. Polygonscan V2 API (Critical — V1 fully deprecated)

**Problem**: All Polygonscan V1 endpoints return `"You are using a deprecated V1 endpoint"` as of May 2026. The V2 endpoint at `api.polygonscan.com/v2/api` returns 404 (not yet deployed). 

**Solution**: Use Etherscan's V2 API with `chainid=137` for Polygon:

```python
POLYGONSCAN_API = "https://api.etherscan.io/v2/api"
POLYGON_CHAIN_ID = "137"

def _call(self, params: dict) -> dict:
    if self.api_key:
        params["apikey"] = self.api_key
    params["chainid"] = POLYGON_CHAIN_ID  # V2 requirement
    resp = requests.get(POLYGONSCAN_API, params=params, timeout=15)
    return resp.json()
```

**Validation**: Tested with `GET /v2/api?chainid=137&module=account&action=txlist&address=0x...&apikey=KEY`. Returns real transaction data. Works for all Polygonscan API modules (account, token, contract).

**Rate limits**: Free tier = 5 calls/sec. With API key = 10 calls/sec. Add 0.25s delay between calls without key, 0.1s with key.

---

## 2. Polymarket API DNS Bypass (curl subprocess)

**Problem**: Australian ISPs (ACMA) DNS-hijack `gamma-api.polymarket.com` to a blocked page. Python `requests` with `verify=False` fails with `SSLV3_ALERT_HANDSHAKE_FAILURE` because Cloudflare's edge at the resolved IP rejects connections without proper SNI.

**Solution**: Use `curl --resolve` subprocess instead of Python requests:

```python
import subprocess, json

GAMMA_IP = "104.18.34.205"  # Resolve via: dig +short gamma-api.polymarket.com @1.1.1.1
HOST = "gamma-api.polymarket.com"

def fetch_markets(limit=100, offset=0):
    url = f"https://{HOST}/markets?limit={limit}&offset={offset}"
    result = subprocess.run([
        "curl", "-s",
        "--resolve", f"{HOST}:443:{GAMMA_IP}",
        url,
        "-H", f"Host: {HOST}",
        "-H", "User-Agent: StealthTrace/2.1",
        "--max-time", "15",
    ], capture_output=True, text=True, timeout=20)
    
    if result.returncode == 0:
        return json.loads(result.stdout)
    return None
```

**Why curl works when requests doesn't**: curl's `--resolve` correctly sets SNI to the hostname while connecting to the IP. Python's urllib3 doesn't do this cleanly with `verify=False` + IP-based URL.

**Alternative for Node.js**: Use `curl --resolve` subprocess or `https.Agent` with custom `lookup` function that returns the bypass IP.

---

## 3. Telegram Bot "Chat Not Found" Pitfall

**Problem**: `curl https://api.telegram.org/bot{TOKEN}/sendMessage -d "chat_id=USER_ID"` returns `400 Bad Request: chat not found` even when the token and chat ID are correct.

**Root cause**: The user has not initiated a conversation with the bot. Telegram bots cannot message a user until the user sends `/start` first. The `getUpdates` endpoint will return empty `[]` until the user starts the bot.

**Fix**: Have the user send `/start` to the bot on Telegram. After that, `getUpdates` will return the chat object with the correct `chat.id`. Then `sendMessage` will work.

**Verification**:
```bash
# Check if user has started the bot
curl -s "https://api.telegram.org/bot${TOKEN}/getUpdates?limit=5" | python3 -c "
import sys,json; d=json.load(sys.stdin)
if d.get('ok') and d['result']:
    for u in d['result']:
        print(u['message']['chat']['id'], u['message']['text'])
else:
    print('No messages — send /start to the bot first')
"
```

---

## 4. Public Polygon RPC Endpoint Status (May 2026)

Many formerly-free RPC endpoints now require authentication. Current status:

| Endpoint | Status | Notes |
|----------|--------|-------|
| `https://polygon-rpc.com` | ❌ 401 — tenant disabled | Requires API key now |
| `https://rpc.ankr.com/polygon` | ❌ 401 — must authenticate | Create free account at ankr.com |
| `https://rpc-mainnet.maticvigil.com` | ❌ Unreachable | Dead |
| `https://polygon.llamarpc.com` | ❌ Unreachable | Dead |
| `https://polygon-mainnet.g.alchemy.com/v2/demo` | ❌ Rate limited | Demo key exhausted quickly |
| `https://1rpc.io/matic` | ✅ Works | Free, no key needed |
| `https://polygon-bor-rpc.publicnode.com` | ✅ Works | Free, no key needed |

**Recommendation**: Use `1rpc.io/matic` as primary, `publicnode.com` as fallback. Both are free with no registration. For production, get a dedicated RPC (Alchemy, Infura, QuickNode).

**eth_getLogs limitations on public RPCs**: Querying logs with >1h block ranges (~1800 blocks) times out on free RPCs due to response size limits. For batch tracing, use Polygonscan API (Section 1) instead of direct RPC.

---

## 5. Polymarket Gamma API Response Format

The Gamma API returns `outcomePrices` as a **JSON string**, not a Python list:

```python
# API returns:
{"outcomePrices": "[\"0.545\", \"0.455\"]"}

# Must parse:
import json
prices_raw = m.get("outcomePrices", "[]")
if isinstance(prices_raw, str):
    prices_raw = json.loads(prices_raw)
yes_price = float(prices_raw[0]) if len(prices_raw) >= 2 else 0.5
```

**Other string-encoded fields**: `outcomes`, `clobTokenIds`, `events` — all JSON strings that need parsing.

**Volume fields**: Multiple volume keys exist — `volume`, `volumeNum`, `volumeClob` are typically identical. `volume24hr`, `volume1wk`, `volume1mo` give time-windowed breakdowns.

---

## 6. xAI Grok API (Python)

```python
import requests

XAI_API_KEY = os.environ["XAI_API_KEY"]
XAI_API_URL = "https://api.x.ai/v1/chat/completions"
XAI_MODEL = "grok-4.20"

def analyze_with_grok(prompt: str, system: str = "You are a trading analyst.") -> dict:
    resp = requests.post(
        XAI_API_URL,
        headers={
            "Authorization": f"Bearer {XAI_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": XAI_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.3,
            "response_format": {"type": "json_object"},
        },
        timeout=30,
    )
    data = resp.json()
    return json.loads(data["choices"][0]["message"]["content"])
```

**Model**: User specifies `grok-4.20` — not `grok-3` or `grok-2`.
