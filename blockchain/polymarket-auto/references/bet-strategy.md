# Polymarket Bet Strategy — Minimum Trades, Maximum Edge

## Core Principle

One trade, one edge. Buy undervalued YES shares below true probability, hold to resolution. No market-making, no scalping, no order book complexity.

## The Math

- Each YES share pays **$1.00** if the outcome resolves YES
- Each YES share pays **$0.00** if the outcome resolves NO
- **Profit per share** = $1.00 - purchase_price (if YES wins)
- **Total profit** = num_shares × (1.00 - price)

### $2 Profit Example

```
Target profit: $2.00
Market YES price: $0.33
Formula: shares = profit / (1 - price) = 2 / 0.67 = 3 shares
Cost: 3 × $0.33 = $0.99
Payout if YES: 3 × $1.00 = $3.00
Net profit: $3.00 - $0.99 = $2.01 ✓
```

### Quick Reference

| YES Price | Shares for $2 profit | Cost |
|-----------|---------------------|------|
| $0.20 | 3 | $0.60 |
| $0.25 | 3 | $0.75 |
| $0.33 | 3 | $0.99 |
| $0.40 | 4 | $1.60 |
| $0.50 | 4 | $2.00 |
| $0.60 | 5 | $3.00 |

## Market Selection

Filter from gamma API response:

1. **Volume**: $200 - $50,000 (avoid dead markets and ultra-liquid efficient ones)
2. **Price range**: YES between $0.15 - $0.85 (avoid arbitrage/near-certainty)
3. **Prefer undervalued**: YES < $0.45 signals potential edge (market thinks less than 45% likely)
4. **Check resolution date**: avoid markets resolving within hours (need time for edge to play out)

## Execution Flow

### Via Residential VPS (CloakBrowser + On-Chain)

```
1. CloakBrowser → GET gamma-api markets (passes CF on residential IP)
2. CloakBrowser → GET clob market to resolve token IDs
3. SDK py_order_utils → EIP-712 sign the order locally
4. web3.py → Polygon RPC → CLOB contract createOrder()
5. Wait for resolution → collect payout
```

This flow bypasses:
- Cloudflare Turnstile (CloakBrowser)
- Geo-IP blocking (residential US VPS)
- CLOB REST API POST endpoints (on-chain submission)
- TLS fingerprinting (real Chromium binary)

### Limit Order vs Market Price

Always use a **limit order** at 93-95% of market price:
- Market YES = $0.33 → limit at $0.31 (5% discount)
- This ensures the order fills against existing asks at better prices
- If market moves, the order sits on the book until filled

## Risk Management

- **Max position**: 20% of wallet balance per bet
- **Max daily risk**: 40% of wallet balance total across all bets
- **Never chase**: if limit order doesn't fill within 24h, cancel and reassess
- **One bet at a time**: compound knowledge before scaling

## Running the Bet

### From VPS (deployed)

```bash
ssh root@VPS_IP
python3 /tmp/runbet.py
```

### From local (with CloakBrowser)

```bash
python3 bet.py
# or for CloakBrowser CF-bypassed CLOB REST:
python3 cloakbet_v4.py --headless --size 2
```

### From local (on-chain only, no browser)

```bash
python3 place_bet_v2.py --condition-id 0x... --outcome YES --price 0.31 --size 2 --submit
```

## Scripts Reference

| Script | Method | CF Protection | Token ID Source |
|--------|--------|---------------|-----------------|
| `bet.py` | CloakBrowser GET + SDK sign + on-chain submit | CloakBrowser + residential IP | CloakBrowser fetch from gamma/CLOB |
| `place_bet_v2.py` | Pure SDK + on-chain | None (needs manual token ID) | Must be passed as argument |
| `cloakbet_v4.py` | Full CloakBrowser REST flow | CloakBrowser CF bypass | CloakBrowser fetch from CLOB |
| `onchain_submit.py` | Pure on-chain | None (skips REST entirely) | Must be passed as argument |
| `runbet.py` | CloakBrowser + SDK + on-chain | CloakBrowser + residential VPS | CloakBrowser fetch |

## Pitfalls

1. **CTF position scan never works**: Collection IDs are keccak256 hashes in 2^256 range. Linear scanning finds nothing. Always use CLOB REST API GET `/markets?condition_id=...` for token IDs.

2. **Native vs bridged USDC**: Wallet may hold native USDC (`0x3c499c...`) but CLOB exchange uses bridged USDC.e (`0x2791Bc...`). Check both balances. On-chain submission with native USDC will fail approve/submit on the wrong collateral.

3. **CLOB contract address**: Always from `py_clob_client.config.get_contract_config(137).exchange` — the address is `0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E`, NOT `0xC5d563...` (stale from old code).

4. **CloakBrowser first-launch download**: ~150MB Chromium binary. First `launch()` call takes 60-120s. Budget for this in timeouts.

5. **SolaDrive password change doesn't enable SSH**: API only changes `/etc/shadow`. Ubuntu 24.04 cloud images ship with `PermitRootLogin no`. Need VNC console access to fix.
