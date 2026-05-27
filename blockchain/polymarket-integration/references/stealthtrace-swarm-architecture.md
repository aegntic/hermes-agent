# StealthTrace Swarm Architecture (May 2026)

Self-learning multi-agent trading swarm for Polymarket obscure edge detection.

## Files

| File | Purpose |
|------|---------|
| `stealthscan.py` | Live market scanner (DNS bypass, 0 API keys) |
| `stealthtrace.py` | LAYER 1-5 wallet hunter (Polygonscan V2 + xAI Grok) |
| `stealthwatch.py` | 15-min real-time monitor + Telegram alerts |
| `swarm_agent.py` | Self-learning trading agent: SCAN→DETECT→RISK→EXECUTE→LEARN |
| `trade_executor.py` | CLOB trading via web3.py (no browser needed) |
| `polygon_rpc.py` | Direct Polygon RPC transfer tracing (eth_getLogs) |

## Docker Cluster

4 trading agents + 1 orchestrator:
- `polyagent-sports` — sports/esports markets
- `polyagent-geopolitics` — geopolitics markets
- `polyagent-tech` — tech/crypto markets
- `polyagent-weather` — weather/climate markets
- `polyagent-orchestrator` — Prometheus metrics (:9090), kill-switch (:9091)

All agents share a SwarmBrain SQLite DB for cross-instance learning.

## Agent Loop

```
SCAN (fetch_markets via DNS bypass)
  → DETECT (edge signals: price deviation >0.25, volume <$100k)
    → RISK (daily exposure <$40, loss <$20, no duplicates, confidence >60%)
      → EXECUTE (CLOB order via web3.py: USDC approve → createOrder)
        → LEARN (log trade, track PnL, update SwarmBrain)
```

## Env Vars

| Var | Required | Purpose |
|-----|----------|---------|
| POLYMARKET_PRIVATE_KEY | For trading | Wallet key for CLOB execution |
| POLYGONSCAN_API_KEY | For tracing | Polygonscan V2 API key |
| XAI_API_KEY | For analysis | xAI Grok-4.20 |
| TELEGRAM_BOT_TOKEN | For alerts | Telegram bot token |
| TELEGRAM_CHAT_ID | For alerts | Telegram chat ID |

## Common Pitfalls

- **web3.py v7**: `geth_poa_middleware` removed — don't import it
- **Polygonscan V1**: fully deprecated — use `api.etherscan.io/v2/api?chainid=137`
- **Polymarket DNS**: use curl --resolve, not raw requests
- **PEP 668**: system pip blocked on Ubuntu 25.10 — use `--break-system-packages` or venv
