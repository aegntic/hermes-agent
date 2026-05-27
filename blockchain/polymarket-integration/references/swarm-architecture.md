# PolyAgent Swarm Architecture (May 2026)

## Overview

The PolyAgent swarm is a multi-agent autonomous trading system for Polymarket. Each agent specializes in a market category (sports, geopolitics, tech, weather) and runs a continuous loop: **scan → detect edge → risk check → execute trade → track PnL → learn**.

## Components

| Component | File | Role |
|-----------|------|------|
| Swarm Agent | `swarm_agent.py` | Self-learning trading loop, category-specialized |
| Trade Executor | `trade_executor.py` | CLOB trading via web3.py + Polygon RPC |
| SwarmBrain | `swarm_agent.py` (class) | Shared SQLite DB for cross-agent learning |
| Stealth Scanner | `stealthscan.py` | Live Polymarket market scanner (DNS bypass) |
| Wallet Tracer | `stealthtrace.py` | LAYER 1-5 wallet detection (Polygonscan V2) |
| Signal Watchdog | `stealthwatch.py` | 15-min edge monitor + Telegram alerts |
| Orchestrator | `orchestrator.py` | Prometheus metrics (:9090), kill-switch (:9091) |

## Agent Loop

```
SCAN: fetch_markets(300) via DNS bypass → Polymarket Gamma API
  ↓
DETECT: filter by volume <$100k, price 0.10-0.90, deviation >0.25
  ↓
RISK: check daily exposure, loss limits, duplicates, confidence
  ↓
EXECUTE: place_order() via CLOB contract (web3.py, Polygon RPC)
  ↓
LEARN: log trade to SwarmBrain, update strategy, feed PnL back
  ↓
SLEEP: 900s, then repeat
```

## SwarmBrain Schema

SQLite at `~/.stealthtrace/swarm_brain.db`:

- **trades**: id, agent_id, category, market_id, question, outcome, price, size, tx_hash, status, pnl, edge_deviation, confidence
- **strategies**: id, category, strategy_name, params, total_trades, wins, total_pnl, sharpe, active
- **learnings**: id, agent_id, category, insight, pnl_impact
- **agent_state**: agent_id, category, capital, peak_capital, daily_pnl, daily_trades, total_trades, win_rate

## Risk Checks

1. Daily exposure cap: $40 total across all trades
2. Daily loss limit: -$20 triggers halt
3. Per-trade max: $10 (1% of typical $1000 bankroll)
4. Duplicate: no same market within 6h
5. Confidence floor: 60 (edge deviation × 100 as proxy)

## Docker Deployment

4 agents + 1 orchestrator. Command:
```bash
cd docker
docker compose up -d  # dry-run mode
POLYMARKET_PRIVATE_KEY=0x... docker compose up -d  # live trading
```

## Telegram Integration

Bot: `@polyaegnt_bot` — sends trade confirmations, edge alerts to configured chat.
Requires user to send `/start` first to register chat ID.
Token and chat ID in `~/.hermes/.env` as `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.
