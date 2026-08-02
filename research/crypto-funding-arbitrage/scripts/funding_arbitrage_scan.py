#!/usr/bin/env python3
"""
Crypto Perpetual Funding Arbitrage Scanner

Scans Hyperliquid vs OKX for funding rate arbitrage opportunities,
generates liquidation heatmaps, and outputs actionable trade setups.

Usage:
    python3 funding_arbitrage_scan.py
    python3 funding_arbitrage_scan.py --json
    python3 funding_arbitrage_scan.py --coins BTC,ETH,SOL
"""

import argparse
import json
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

HL_API = "https://api.hyperliquid.xyz/info"
OKX_API = "https://www.okx.com/api/v5"

DEFAULT_COINS = [
    "BTC", "ETH", "SOL", "HYPE", "SUI", "ARB", "OP", "APT",
    "DOGE", "XRP", "LINK", "AVAX", "NEAR", "ATOM", "UNI",
    "WIF", "FARTCOIN", "TRUMP", "PEPE", "BONK"
]

def hl_post(payload: dict) -> dict:
    resp = requests.post(HL_API, json=payload, timeout=15)
    resp.raise_for_status()
    return resp.json()

def okx_get(endpoint: str, params: dict = None) -> dict:
    resp = requests.get(f"{OKX_API}{endpoint}", params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()

def fetch_hl_data() -> Tuple[dict, dict]:
    """Returns (meta, coin_to_ctx)"""
    data = hl_post({"type": "metaAndAssetCtxs"})
    meta = data[0]
    ctxs = data[1]
    coin_to_ctx = {}
    for u, ctx in zip(meta["universe"], ctxs):
        if not u.get("isDelisted"):
            coin_to_ctx[u["name"]] = {**ctx, "maxLeverage": u.get("maxLeverage", 50)}
    return meta, coin_to_ctx

def fetch_hl_funding_history(coin: str, days: int = 7) -> List[float]:
    start = int((datetime.now() - timedelta(days=days)).timestamp() * 1000)
    data = hl_post({"type": "fundingHistory", "coin": coin, "startTime": start})
    return [float(h["fundingRate"]) for h in data]

def fetch_okx_funding(symbols: List[str]) -> pd.DataFrame:
    rows = []
    for sym in symbols:
        inst = f"{sym}-USDT-SWAP"
        try:
            data = okx_get("/public/funding-rate", {"instId": inst})
            if data["code"] == "0" and data["data"]:
                d = data["data"][0]
                rate = float(d["fundingRate"])
                rows.append({"symbol": sym, "funding_8h": rate, "annualized": rate * 3 * 365 * 100})
        except Exception:
            pass
    return pd.DataFrame(rows)

def fetch_okx_oi(symbols: List[str]) -> pd.DataFrame:
    rows = []
    for sym in symbols:
        inst = f"{sym}-USDT-SWAP"
        try:
            data = okx_get("/public/open-interest", {"instId": inst, "instType": "SWAP"})
            if data["code"] == "0" and data["data"]:
                d = data["data"][0]
                rows.append({"symbol": sym, "oi_usd": float(d["oiCcy"])})
        except Exception:
            pass
    return pd.DataFrame(rows)

def estimate_liquidation_clusters(coin: str, ctx: dict) -> List[dict]:
    mark = float(ctx.get("markPx", 0))
    oi = float(ctx.get("openInterest", 0))
    max_lev = ctx.get("maxLeverage", 20)
    if mark == 0 or oi == 0:
        return []
    clusters = []
    lev_buckets = [(5, 0.25), (10, 0.35), (20, 0.25), (max_lev, 0.15)]
    mm = 0.005
    for lev, w in lev_buckets:
        oi_b = oi * w
        if oi_b < 1000: continue
        clusters.append({
            "coin": coin, "side": "long", "leverage": lev,
            "liq_price": mark * (1 - 1/lev + mm),
            "dist_pct": (mark - mark * (1 - 1/lev + mm)) / mark * 100,
            "oi_at_risk": oi_b, "mark": mark
        })
        clusters.append({
            "coin": coin, "side": "short", "leverage": lev,
            "liq_price": mark * (1 + 1/lev - mm),
            "dist_pct": (mark * (1 + 1/lev - mm) - mark) / mark * 100,
            "oi_at_risk": oi_b, "mark": mark
        })
    return clusters

def funding_regime(rates: List[float]) -> str:
    if not rates: return "unknown"
    avg = np.mean(rates)
    recent = rates[-3:] if len(rates) >= 3 else rates
    cp = all(r > 0 for r in recent)
    cn = all(r < 0 for r in recent)
    if avg > 0.0003 and cp: return "overheated_long"
    elif avg > 0.0001 and cp: return "bullish_carry"
    elif avg < -0.0002 and cn: return "overheated_short"
    elif avg < -0.00005 and cn: return "bearish_carry"
    return "neutral"

def carry_metrics(funding_8h: float, spot: float, perp: float, notional: float = 100000) -> dict:
    if funding_8h <= 0: return {"viable": False}
    annual = funding_8h * 3 * 365 * 100
    monthly = funding_8h * 3 * 30 * notional
    basis = (perp - spot) / spot * 100
    return {"annualized_pct": annual, "monthly_usd": monthly, "basis_pct": basis, "viable": annual > 10}

def generate_setups(hl_by_coin: dict, okx_funding: pd.DataFrame, okx_oi: pd.DataFrame, coins: List[str]) -> List[dict]:
    setups = []
    all_clusters = []
    for c in coins:
        if c in hl_by_coin:
            all_clusters.extend(estimate_liquidation_clusters(c, hl_by_coin[c]))
    
    for coin in coins:
        ctx = hl_by_coin.get(coin)
        if not ctx: continue
        
        hl_fr = float(ctx.get("funding", 0))
        hl_mark = float(ctx.get("markPx", 0))
        hl_oracle = float(ctx.get("oraclePx", hl_mark))
        hl_premium = float(ctx.get("premium", 0))
        
        okx_row = okx_funding[okx_funding["symbol"] == coin]
        if okx_row.empty: continue
        okx_fr = okx_row.iloc[0]["funding_8h"]
        
        spot, perp = hl_oracle, hl_mark
        
        # 1. Cash-carry on HL
        if hl_fr > 0.0001:
            cm = carry_metrics(hl_fr, spot, perp)
            if cm["viable"]:
                setups.append({
                    "name": f"{coin} Cash-Carry (Hyperliquid)",
                    "type": "delta_neutral_carry", "exchange": "Hyperliquid",
                    "entry": f"Long spot {coin} + Short {coin}-PERP on HL",
                    "funding_8h": f"{hl_fr*100:.4f}%",
                    "annualized_yield": f"{cm['annualized_pct']:.1f}%",
                    "monthly_usd_100k": f"${cm['monthly_usd']:,.0f}",
                    "risk": "Funding flips negative, liquidation on short leg (use 3-5x lev)",
                    "exit": "Close when funding < 0.005% 8h or premium compresses >50%",
                })
        
        # 2. Cross-exchange funding arb
        spread_8h = abs(hl_fr - okx_fr)
        spread_annual = spread_8h * 3 * 365 * 100
        if spread_annual > 5:
            direction = "Short HL perp + Long OKX spot" if hl_fr > okx_fr else "Short OKX perp + Long HL spot"
            setups.append({
                "name": f"{coin} Cross-Exchange Funding Arb",
                "type": "funding_arb", "exchange": "HL + OKX",
                "entry": direction,
                "funding_8h": f"HL: {hl_fr*100:.4f}% vs OKX: {okx_fr*100:.4f}%",
                "annualized_yield": f"{spread_annual:.1f}%",
                "monthly_usd_100k": f"${spread_annual/12*1000:.0f}",
                "risk": "Execution slippage, funding convergence, exchange downtime",
                "exit": "When spread < 2% annualized or before funding payment",
            })
        
        # 3. Liquidation cascade (longs)
        coin_clusters = [c for c in all_clusters if c["coin"] == coin]
        longs = [c for c in coin_clusters if c["side"] == "long"]
        shorts = [c for c in coin_clusters if c["side"] == "short"]
        
        if longs and hl_fr > 0.0002:
            nearest = min(longs, key=lambda x: x["dist_pct"])
            if nearest["dist_pct"] < 10:
                setups.append({
                    "name": f"{coin} Long Liquidation Cascade",
                    "type": "liq_cascade", "exchange": "Hyperliquid",
                    "entry": f"Short {coin} perp on HL (scale in as cascade triggers)",
                    "funding_8h": f"{hl_fr*100:.4f}%",
                    "annualized_yield": "Tactical (hours-days)",
                    "monthly_usd_100k": "Variable",
                    "risk": "Sharp reversal if cascade exhausts, funding cost while short",
                    "exit": f"Cover at ${nearest['liq_price']:,.0f} or when OI drops >30%",
                })
        
        # 4. Short squeeze setup
        if hl_fr < -0.0001 and shorts:
            nearest = min(shorts, key=lambda x: x["dist_pct"])
            if nearest["dist_pct"] < 10:
                setups.append({
                    "name": f"{coin} Short Squeeze Setup",
                    "type": "short_squeeze", "exchange": "Hyperliquid",
                    "entry": f"Long {coin} perp on HL",
                    "funding_8h": f"{hl_fr*100:.4f}%",
                    "annualized_yield": "Tactical + funding rebate",
                    "monthly_usd_100k": "Variable",
                    "risk": "Further downside before squeeze, funding cost while long",
                    "exit": f"Take profit at ${nearest['liq_price']:,.0f} or funding normalizes",
                })
    
    return setups, all_clusters

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--coins", help="Comma-separated coin list")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--days", type=int, default=7, help="Funding history days")
    args = parser.parse_args()
    
    coins = [c.strip().upper() for c in args.coins.split(",")] if args.coins else DEFAULT_COINS
    
    meta, hl_by_coin = fetch_hl_data()
    active = [c for c in coins if c in hl_by_coin]
    
    okx_funding = fetch_okx_funding(active)
    okx_oi = fetch_okx_oi(active)
    
    # Funding history for regime
    regimes = {}
    for c in active:
        hist = fetch_hl_funding_history(c, args.days)
        regimes[c] = funding_regime(hist)
    
    setups, clusters = generate_setups(hl_by_coin, okx_funding, okx_oi, active)
    
    output = {
        "timestamp": datetime.now().isoformat(),
        "active_coins": active,
        "regimes": regimes,
        "setups": setups,
        "liquidation_clusters": clusters[:50]  # limit
    }
    
    if args.json:
        print(json.dumps(output, indent=2, default=str))
    else:
        print("=" * 80)
        print("HYPERLIQUID vs OKX FUNDING ARBITRAGE SCANNER")
        print(f"Generated: {output['timestamp']}")
        print(f"Active coins: {active}")
        print("=" * 80)
        
        print("\nFUNDING REGIMES (7d):")
        for c, r in regimes.items():
            print(f"  {c}: {r}")
        
        print(f"\nACTIONABLE SETUPS ({len(setups)}):")
        for i, s in enumerate(setups, 1):
            print(f"\n{i}. {s['name']} [{s['type']}] ({s['exchange']})")
            print(f"   Entry: {s['entry']}")
            print(f"   Funding: {s['funding_8h']} | Annualized: {s['annualized_yield']} | Monthly/100k: {s['monthly_usd_100k']}")
            print(f"   Risk: {s['risk']}")
            print(f"   Exit: {s['exit']}")
        
        print("\n" + "=" * 80)
        print("LIQUIDATION HEATMAP (nearest clusters)")
        print("=" * 80)
        for coin in active:
            c_clusters = [c for c in clusters if c["coin"] == coin]
            longs = sorted([c for c in c_clusters if c["side"] == "long"], key=lambda x: x["dist_pct"])
            shorts = sorted([c for c in c_clusters if c["side"] == "short"], key=lambda x: x["dist_pct"])
            if longs and shorts:
                mark = hl_by_coin[coin].get("markPx", 0)
                print(f"\n{coin} (mark: ${float(mark):,.2f})")
                print(f"  ↓ Long liq: ${longs[0]['liq_price']:,.2f} ({longs[0]['dist_pct']:.1f}% down) @ {longs[0]['leverage']}x, OI risk ~${longs[0]['oi_at_risk']:,.0f}")
                print(f"  ↑ Short liq: ${shorts[0]['liq_price']:,.2f} ({shorts[0]['dist_pct']:.1f}% up) @ {shorts[0]['leverage']}x, OI risk ~${shorts[0]['oi_at_risk']:,.0f}")

if __name__ == "__main__":
    main()