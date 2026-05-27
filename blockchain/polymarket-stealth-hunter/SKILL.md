---
name: polymarket-stealth-hunter
description: Autonomous Polymarket obscure-edge detection system — market scanning, LAYER 1-5 wallet tracing, Docker multi-agent orchestration, Telegram alerts, and OPSEC counter-detection. Use when building or operating the StealthTrace pipeline.
version: 1.0.0
author: Hermes Apollo
license: MIT
metadata:
  hermes:
    tags: [polymarket, stealth, trading, scanner, polygon, edge-detection, obscure-markets, opspec]
    related_skills: [polymarket-integration]
---

# Polymarket Stealth Hunter

Autonomous pipeline for detecting information asymmetry edge on obscure Polymarket markets. Scans low-volume markets for price deviation signals, traces wallet funding through Polygonscan, and orchestrates multi-agent Docker instances with OPSEC isolation.

## When To Use

- Building an automated Polymarket edge scanner
- Tracing stealth wallet funding through on-chain data
- Setting up multi-agent parallel scanning with network isolation
- Implementing Telegram alerts for obscure market signals
- Writing OPSEC protocols for on-chain trading operations

## System Architecture

```
┌──────────────────────────────────────────────────────┐
│                  CRON (every 4h)                      │
│              or stealthwatch.py (every 15min)          │
└──────────────────────┬───────────────────────────────┘
                       ▼
┌──────────────────────────────────────────────────────┐
│              stealthscan.py                           │
│  Live market scanner (0 API keys, DNS bypass)         │
│  Fetches 500+ markets, categorizes, detects edge       │
└──────────────────────┬───────────────────────────────┘
                       ▼
┌──────────────────────────────────────────────────────┐
│              stealthtrace.py                          │
│  LAYER 1-5 wallet detection (needs POLYGONSCAN_KEY)   │
│  L1: Funding trace from seed whales                   │
│  L2: Obscure market mastery (>65% win rate)           │
│  L3: Timing anomaly detection                         │
│  L4: Low-profile scoring                              │
│  L5: Multi-wallet cluster detection                   │
└──────────────────────┬───────────────────────────────┘
                       ▼
┌──────────────────────────────────────────────────────┐
│              xAI Grok-4.20                            │
│  Behavioral analysis, edge type classification        │
│  Confidence scoring, recommended action                │
└──────────────────────┬───────────────────────────────┘
                       ▼
┌──────────────────────────────────────────────────────┐
│              Telegram / Cron Delivery                  │
│  Formatted operator reports with TOP 3 signals        │
│  HIGH edge alerts pushed immediately                  │
└──────────────────────────────────────────────────────┘
```

## Quick Start

```bash
# 1. Market-only scan (0 API keys needed)
cd ~/AE/01_Laboratory/polymarket-auto
python3 stealthscan.py

# 2. Full wallet tracing (needs Polygonscan key)
export POLYGONSCAN_API_KEY=your_key
python3 stealthtrace.py --top 5

# 3. Real-time monitor (needs valid Telegram token)
python3 stealthwatch.py

# 4. Multi-agent Docker deployment
cd docker && bash start.sh
```

## Telegram Alerts Setup

Bot token from @BotFather. Chat ID discovered via polling:

```bash
TOKEN="123:abc"
curl -s "https://api.telegram.org/bot${TOKEN}/getUpdates?limit=3"
```

**Pitfall — bot needs /start first:** The user MUST send `/start` to the bot on Telegram before the bot can send messages to that chat. Without it, `sendMessage` returns `"Bad Request: chat not found"`. The `getUpdates` endpoint returns an empty result array until someone has messaged the bot.

**Working delivery pattern:**
```python
resp = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={
    "chat_id": "654439651",
    "text": "Alert text here",
    "parse_mode": "HTML",
})
```

Bot permissions (BotFather): `/setprivacy` → DISABLED (for group access). No other settings needed for push-only alerts.

```bash
# 1. Market-only scan (0 API keys needed)
cd ~/AE/01_Laboratory/polymarket-auto
python3 stealthscan.py

# 2. Full wallet tracing (needs Polygonscan key)
export POLYGONSCAN_API_KEY=your_key
python3 stealthtrace.py --top 5

# 3. Real-time monitor (needs valid Telegram token)
python3 stealthwatch.py

# 4. Multi-agent Docker deployment
cd docker && bash start.sh
```

## Requirements

| Component | API Key | Registration |
|-----------|---------|-------------|
| stealthscan.py | None | — |
| stealthtrace.py | `POLYGONSCAN_API_KEY` | polygonscan.com (free) |
| stealthwatch.py | `TELEGRAM_BOT_TOKEN` | @BotFather |
| xAI analysis | `XAI_API_KEY` | x.ai |

## Edge Detection Filters

Current production thresholds (May 2026, tuned against 500-market live scan):

| Filter | HIGH | MEDIUM | Rationale |
|--------|------|--------|-----------|
| Volume | < $100k | < $100k | Obscure threshold |
| Price range | 0.10–0.90 | 0.10–0.90 | Exclude extreme long-shots |
| Deviation | > 0.25 | > 0.15 | Price distance from 0.50 |
| Min volume | > $50 | > $50 | Exclude dead markets |

Without the price range filter, 155/169 obscure markets flagged as HIGH edge (mostly extreme long-shots at 0.002 yes — consensus, not edge). With the filter: 9 genuine HIGH edge signals from 169 obscure markets.

## Live Scan Results (May 8 2026)
## Live Scan Results

### May 13 2026 (200 markets scanned)
| Signal | Count | Notes |
|--------|-------|-------|
| HIGH edge | 2 | Weinstein sentencing pair only |
| MEDIUM edge | 0 | — |
| Total obscure | 2 | Volume $50k–$100k range |

Top categories: `other` (2/2 markets) — no hits in sports_niche, esports, geopolitics, etc.

**Key finding**: Only 2 markets cleared all filters. Both are the same event cluster
(Weinstein sentencing), both priced at 0.074–0.080 yes — below the documented 0.10 price
floor. This is a **code/doc drift problem** (see Pitfalls below).

### May 8 2026 (500 markets scanned)
| Signal | Count | Category |
|--------|-------|----------|
| HIGH edge | 9 | sports_niche (6), esports_gaming (3) |
| MEDIUM edge | 7 | mixed |

See [edge-filter-derivation.md](references/edge-filter-derivation.md) for full methodology.

### Category Distribution (May 8 baseline)
- sports_niche: 92/169 obscure markets (dominant)
- esports_gaming: present
- legal, geopolitics, weather, tech: minor or zero

---

## Pitfalls

### Code/Doc Filter Drift
The `stealthscan.py` code uses `dev > 0.30` for HIGH threshold, but the
[edge-filter-derivation.md](references/edge-filter-derivation.md) documents `> 0.25`.
More critically, the documented price range filter `0.10 < yes_price < 0.90` is **not
implemented in the code** — markets at 0.074 yes are flagged HIGH when they should be
excluded. Fix: add `if yes < 0.10 or yes > 0.90: continue` before the deviation check in
`scan()`, and align thresholds.

### Volume Sweet Spot
Gamma API default sort biases toward active/higher-volume markets. For deeper obscure
coverage, use ascending volume sort or paginate beyond offset 200. The $50k–$100k range
is ~34% of active markets — viable hunting ground.

## Polygonscan V2 Migration

V1 API (all endpoints at `api.polygonscan.com/api`) fully deprecated May 2026. The correct V2 endpoint is:

```
Base URL: https://api.etherscan.io/v2/api
Required params: chainid=137, apikey=<key>, module=account, action=tokentx|txlist
```

The `/v2/api` path on `api.polygonscan.com` returns 404 — Polygonscan hasn't deployed V2 on their own domain. Use the Etherscan multi-chain V2 API with `chainid=137` instead. Confirmed working May 2026.

**Working example:**
```python
resp = requests.get("https://api.etherscan.io/v2/api", params={
    "chainid": "137",
    "module": "account",
    "action": "tokentx",
    "contractaddress": "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174",
    "address": WALLET,
    "page": "1",
    "offset": "100",
    "sort": "desc",
    "apikey": KEY,
})
```

Rate limit: 5 calls/sec on free tier. Add `params["chainid"] = "137"` to every call.

Fallback without Polygonscan: direct Polygon JSON-RPC (public RPCs have response size limits and rate limits — not practical for batch scanning). Use `polygon_rpc.py` for targeted single-wallet queries only.

## Polymarket API DNS Bypass

Australian ISPs (ACMA) DNS-hijack Polymarket domains to `blocked.broadband.net.au`. Fix: use `curl --resolve` with Cloudflare edge IP. Python `requests` does NOT work (Cloudflare rejects TLS without proper SNI, `verify=False` gives SSLV3_ALERT_HANDSHAKE_FAILURE). Use `subprocess` + curl:

```bash
# Working pattern — confirmed May 2026
GAMMA_IP="104.18.34.205"
HOST="gamma-api.polymarket.com"
curl -s --resolve "$HOST:443:$GAMMA_IP" \
  "https://$HOST/markets?limit=100" \
  -H "Host: $HOST" \
  -H "User-Agent: StealthTrace/2.1"
```

The IP `104.18.34.205` is Cloudflare's edge for Polymarket. Resolve fresh: `dig +short gamma-api.polymarket.com @1.1.1.1`.

**Data format pitfalls:**
- `outcomePrices` is a JSON string (`"[\"0.545\", \"0.455\"]"`), not a Python list — must `json.loads()` first
- Volume has aliases: `volume`, `volumeNum`, `volumeClob` for total; `volume24hrClob`, `volume1wkClob` for windows
- Leaderboard endpoint anonymizes wallet addresses (`user: ""`) — use Polygonscan for wallet discovery instead

## Docker Multi-Agent Orchestration

Four isolated agent instances by category (sports, geopolitics, tech, weather) plus orchestrator for cross-instance cluster detection and Prometheus metrics. Each agent runs `stealthwatch.py` continuously (15min scan loop → detect → Telegram alert → sleep).

**Pitfall — CMD vs command override:** `docker compose up -d --force-recreate` recreates containers but does NOT rebuild images. If you change the Dockerfile CMD (from one-shot `stealthscan.py` to continuous `stealthwatch.py`), you MUST run `docker compose build --no-cache` first, then `docker compose up -d`. Otherwise containers restart-loop because they exit immediately.

**Pitfall — build context:** The Dockerfile references files from the parent directory (`stealthscan.py`, etc.). Either copy them into the docker/ build context before building, or adjust the build context in compose. Current setup copies files explicitly.

**`.env` file pattern** for docker compose (put in docker/ directory):
```
POLYGONSCAN_API_KEY=your_key
XAI_API_KEY=your_key
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

**Deployment:**
```bash
cd docker
cp ../stealthscan.py ../stealthtrace.py ../stealthwatch.py .  # copy build deps
docker compose build --no-cache
docker compose up -d
sleep 5 && docker compose ps             # verify all Up
curl localhost:9090/health               # orchestrator OK?
docker compose logs --tail=5 sports      # confirm scan ran
```

**Systemd auto-start** (service file at `docker/stealthtrace-cluster.service`):
```bash
sudo cp docker/stealthtrace-cluster.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable stealthtrace-cluster.service
```

**Status & control:**
```bash
docker compose ps                    # all containers
docker compose logs -f sports        # tail specific agent
curl localhost:9090/metrics          # Prometheus
curl -X POST localhost:9091/killswitch  # emergency stop
docker compose down                  # stop all
```

## OPSEC Integration

The system includes a full counter-detection playbook (`OPSEC.md`) covering:
- Wallet architecture (generation, rotation, balances)
- Trade execution (sizing randomization, timing delays, limit orders)
- Decoy wallets + graph poisoning
- Copycat detection with escalation protocol
- Kill-switch triggers and emergency procedures
- Burn-and-rebuild protocol after edge compression
- Real case study: operator reverse-engineered, $11k lost

## References

- **[edge-filter-derivation.md](references/edge-filter-derivation.md)** — 500-market scan methodology: how naive filters produced 153 false positives, the price range fix (0.10-0.90), final 9 genuine HIGH edge signals, category keyword tuning, volume distribution analysis
- **[stealth-scan-patterns.md](references/stealth-scan-patterns.md)** — Live scan methodology: edge detection filter derivation, category keyword tuning, volume distribution analysis, subprocess+curl DNS bypass pattern
- **[docker-orchestration.md](references/docker-orchestration.md)** — Multi-agent Docker architecture: Dockerfile, docker-compose.yml, orchestrator with Prometheus + kill-switch, staggered launch script
