#!/usr/bin/env python3
"""Live Solana wallet evidence watcher.

Polls DexScreener public Solana listings, validates token activity through Solana
RPC, and writes evidence-backed wallet candidates as JSONL. No synthetic wallets,
no inferred tx claims: every row has a token address and tx signature returned by RPC.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEX_ENDPOINTS = [
    "https://api.dexscreener.com/token-profiles/latest/v1",
    "https://api.dexscreener.com/token-boosts/latest/v1",
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def http_json(url: str, timeout: int = 12) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "solana-wallet-evidence-watcher/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def rpc(rpc_url: str, method: str, params: list[Any]) -> Any:
    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    req = urllib.request.Request(
        rpc_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "solana-wallet-evidence-watcher/0.1"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "error" in body:
        raise RuntimeError(body["error"])
    return body.get("result")


def load_seen(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {line.strip() for line in path.read_text().splitlines() if line.strip()}


def save_seen(path: Path, seen: set[str]) -> None:
    path.write_text("\n".join(sorted(seen)) + ("\n" if seen else ""))


def latest_solana_tokens() -> list[dict[str, Any]]:
    tokens: list[dict[str, Any]] = []
    for endpoint in DEX_ENDPOINTS:
        try:
            data = http_json(endpoint)
        except Exception as exc:
            print(json.dumps({"ts": now(), "level": "warn", "source": endpoint, "error": str(exc)}), flush=True)
            continue
        for item in data if isinstance(data, list) else []:
            if item.get("chainId") == "solana" and item.get("tokenAddress"):
                tokens.append(item)
    dedup: dict[str, dict[str, Any]] = {}
    for token in tokens:
        dedup[token["tokenAddress"]] = token
    return list(dedup.values())


def token_balances(tx: dict[str, Any], token_address: str) -> tuple[dict[str, float], dict[str, float]]:
    meta = tx.get("meta") or {}
    pre: dict[str, float] = {}
    post: dict[str, float] = {}
    for field, target in [("preTokenBalances", pre), ("postTokenBalances", post)]:
        for bal in meta.get(field) or []:
            if bal.get("mint") != token_address:
                continue
            owner = bal.get("owner")
            amount = ((bal.get("uiTokenAmount") or {}).get("uiAmount"))
            if owner and amount is not None:
                target[owner] = target.get(owner, 0.0) + float(amount)
    return pre, post


def signer_wallets(tx: dict[str, Any]) -> list[str]:
    keys = ((tx.get("transaction") or {}).get("message") or {}).get("accountKeys") or []
    signers = []
    for key in keys:
        if isinstance(key, dict) and key.get("signer"):
            pubkey = key.get("pubkey")
            if pubkey:
                signers.append(pubkey)
    return signers


def evidence_from_tx(rpc_url: str, token: dict[str, Any], sig_info: dict[str, Any]) -> list[dict[str, Any]]:
    signature = sig_info.get("signature")
    if not signature:
        return []
    tx = rpc(
        rpc_url,
        "getTransaction",
        [signature, {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0, "commitment": "confirmed"}],
    )
    if not tx:
        return []
    token_address = token["tokenAddress"]
    pre, post = token_balances(tx, token_address)
    signers = signer_wallets(tx)
    rows = []
    for wallet in set(pre) | set(post) | set(signers):
        delta = post.get(wallet, 0.0) - pre.get(wallet, 0.0)
        if abs(delta) <= 0.0 and wallet not in signers:
            continue
        rows.append(
            {
                "timestamp": now(),
                "event_type": "wallet_trade_observed",
                "wallet_address": wallet,
                "token_address": token_address,
                "token_url": token.get("url"),
                "description": token.get("description"),
                "tx_signature": signature,
                "slot": tx.get("slot") or sig_info.get("slot"),
                "block_time": tx.get("blockTime"),
                "token_delta_ui": delta,
                "signer": wallet in signers,
                "source": "dexscreener_latest_plus_solana_rpc",
                "validation": {"is_valid": True, "confirmations": sig_info.get("confirmationStatus") or "confirmed"},
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rpc-url", default="https://api.mainnet-beta.solana.com")
    parser.add_argument("--out", default="/tmp/ghostledger-wallet-hunter.jsonl")
    parser.add_argument("--state", default="/tmp/ghostledger-wallet-hunter.seen")
    parser.add_argument("--tokens-per-loop", type=int, default=5)
    parser.add_argument("--sigs-per-token", type=int, default=2)
    parser.add_argument("--tx-sleep", type=float, default=2.0)
    parser.add_argument("--loop-sleep", type=float, default=60.0)
    args = parser.parse_args()

    out = Path(args.out)
    state = Path(args.state)
    seen = load_seen(state)
    print(json.dumps({"ts": now(), "level": "info", "msg": "hunter_start", "out": str(out)}), flush=True)
    while True:
        found_this_loop = 0
        for token in latest_solana_tokens()[: args.tokens_per_loop]:
            token_address = token["tokenAddress"]
            try:
                sigs = rpc(
                    args.rpc_url,
                    "getSignaturesForAddress",
                    [token_address, {"limit": args.sigs_per_token, "commitment": "confirmed"}],
                ) or []
            except Exception as exc:
                print(json.dumps({"ts": now(), "level": "warn", "token": token_address, "error": str(exc)}), flush=True)
                time.sleep(args.tx_sleep)
                continue
            for sig_info in sigs:
                signature = sig_info.get("signature")
                if not signature or signature in seen:
                    continue
                try:
                    rows = evidence_from_tx(args.rpc_url, token, sig_info)
                except Exception as exc:
                    print(json.dumps({"ts": now(), "level": "warn", "signature": signature, "error": str(exc)}), flush=True)
                    seen.add(signature)
                    time.sleep(args.tx_sleep)
                    continue
                seen.add(signature)
                if rows:
                    with out.open("a") as fh:
                        for row in rows:
                            fh.write(json.dumps(row, sort_keys=True) + "\n")
                    found_this_loop += len(rows)
                    print(json.dumps({"ts": now(), "level": "hit", "signature": signature, "rows": len(rows), "out": str(out)}), flush=True)
                time.sleep(args.tx_sleep)
        save_seen(state, seen)
        print(json.dumps({"ts": now(), "level": "info", "msg": "loop_complete", "new_wallet_rows": found_this_loop, "seen_txs": len(seen)}), flush=True)
        time.sleep(args.loop_sleep)


if __name__ == "__main__":
    main()
