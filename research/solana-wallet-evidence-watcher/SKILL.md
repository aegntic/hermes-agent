---
name: solana-wallet-evidence-watcher
description: 'Run a live Solana wallet evidence watcher for memecoin/launch-token intelligence. Covers the full pipeline - DexScreener polling, wallet evidence collection, deterministic scoring (fragile/dump_predictor/noncopyable), insider pattern detection (delta fingerprints, slot bundles, pre-launch positioning, coordination rings, exit asymmetry). Use when building or running autonomous wallet intelligence, scoring wallets, detecting insider rings, or monitoring dump predictors.'
---

# Solana Wallet Evidence Watcher

Use this when the task is operational wallet discovery, not analysis prose: the user expects a running process that finds wallets from live chain/source data and keeps going.

## Workflow

1. Check whether the real collector is running before building anything temporary:
   - `ps -eo pid,etime,cmd | grep -E 'ghostledger|collector|wallet' | grep -v grep || true`
   - Inspect the project collector entrypoint. If source adapters are TODO/commented out, say that plainly.

2. Check existing evidence files and Redis channels:
   - `redis-cli pubsub channels 'mas:ghostledger:*'` if Redis is reachable.
   - Look for JSONL/log outputs only as evidence indexes; do not treat them as truth unless each row has a token address and tx signature.

3. If no collector is producing data, start `scripts/wallet_hunter.py` from this skill or create an equivalent watcher:
   - Load the script path with `skill_view('solana-wallet-evidence-watcher', file_path='scripts/wallet_hunter.py')` if you need to copy or inspect it.
   - Poll DexScreener latest Solana token profiles/boosts.
   - For each token address, call Solana RPC `getSignaturesForAddress`.
   - For each signature, call `getTransaction` with `jsonParsed`.
   - Extract wallets only from signers or token balance owner deltas for that exact mint.
   - Write JSONL rows containing `wallet_address`, `token_address`, `tx_signature`, `slot`, `block_time`, `token_delta_ui`, source, and validation metadata.

4. Keep it running in the background with Hermes process tracking:
   - Start with `terminal(..., background=true, watch_patterns=['"level": "hit"'])` while proving the watcher can find evidence.
   - Report the `session_id`, JSONL output path, and exact tail command.
   - Once hits are frequent, stop the watch-pattern process and restart it without `watch_patterns` to avoid notification spam. Use `notify_on_complete=true` only as a lifecycle guard for unexpected exits.

5. Throttle public RPC aggressively:
   - Public `https://api.mainnet-beta.solana.com` rate-limits quickly.
   - Start with at most 5 tokens per loop, 2 signatures per token, 2 seconds between tx fetches, and 60 seconds between loops.
   - Sleep after both successful transaction fetches and failed/429 transaction fetches; otherwise a burst of errors can bypass normal throttling and hammer public RPC.
   - If the user has Helius/Triton/QuickNode, switch to that RPC before increasing rate.

6. When watch-pattern hit notifications arrive, summarize the live evidence instead of only echoing the hit lines:
   - totals: evidence rows, unique wallets, positive buyer rows, negative/sell rows, unique token clusters.
   - token clusters: group positive rows by `token_address`, report positive row count, unique buyers, and positive delta sum.
   - repeat-wallet leaderboard: group positive rows by wallet, sort by hit count then size, and separate frequency candidates from size candidates.
   - cross-token wallets: explicitly surface wallets with positive deltas on 2+ token addresses; these are higher-priority candidates than single-token repeat wallets because single-token repeat may be a pool/market-maker/launch-specific artifact.
   - keep reminding that positive `token_delta_ui` is buyer/receiver evidence, not proof of profit or copyability.
   - If hit notifications become noisy, do not answer every raw hit with a full report. Poll the JSONL file and provide batched snapshots that emphasize changes in top clusters, repeat wallets, and new cross-token candidates.
   - For sustained runs, create a rolling leaderboard process that rewrites `/tmp/ghostledger-leaderboard.txt` and `/tmp/ghostledger-leaderboard.json` every 60 seconds, then tell the user to monitor with `watch -n 30 cat /tmp/ghostledger-leaderboard.txt` instead of relying on chat notifications.

## Evidence rules

- Never invent wallets, tx signatures, PnL, token names, or validation links.
- A row is only a candidate if the wallet is present in signer data or token-balance owner deltas for a real RPC transaction.
- Positive `token_delta_ui` means buyer/receiver for the mint in that transaction; negative means seller/sender/LP movement. Do not call all rows buyers.
- Treat DexScreener as discovery, not validation. Solana RPC transaction data is the validation source.

## Quick commands

Summarize current output, including cross-token candidates:

```bash
python3 - <<'PY'
import json, pathlib, collections
p=pathlib.Path('/tmp/ghostledger-wallet-hunter.jsonl')
rows=[json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
pos=[r for r in rows if r.get('token_delta_ui',0)>0]
print('rows',len(rows),'unique_wallets',len({r['wallet_address'] for r in rows}),'positive_buyer_rows',len(pos),'unique_tokens',len({r['token_address'] for r in rows}))
by_token=collections.defaultdict(list)
by_wallet=collections.defaultdict(list)
for r in pos:
    by_token[r['token_address']].append(r)
    by_wallet[r['wallet_address']].append(r)
print('\nTOP_TOKENS')
for t,rs in sorted(by_token.items(), key=lambda kv: (len(kv[1]), sum(r.get('token_delta_ui',0) for r in kv[1])), reverse=True)[:10]:
    print(t, 'rows', len(rs), 'buyers', len({r['wallet_address'] for r in rs}), 'delta_sum', sum(r.get('token_delta_ui',0) for r in rs))
print('\nREPEAT_WALLETS')
for w,rs in sorted(by_wallet.items(), key=lambda kv: (len(kv[1]), sum(r.get('token_delta_ui',0) for r in kv[1])), reverse=True):
    if len(rs) >= 2:
        print(w, 'hits', len(rs), 'tokens', len({r['token_address'] for r in rs}), 'delta_sum', sum(r.get('token_delta_ui',0) for r in rs))
print('\nCROSS_TOKEN_WALLETS')
for w,rs in sorted(by_wallet.items(), key=lambda kv: len({r['token_address'] for r in kv[1]}), reverse=True):
    toks={r['token_address'] for r in rs}
    if len(toks) > 1:
        print(w, 'hits', len(rs), 'tokens', sorted(toks), 'delta_sum', sum(r.get('token_delta_ui',0) for r in rs))
PY
```

Tail live evidence:

```bash
tail -f /tmp/ghostledger-wallet-hunter.jsonl
```

## Deterministic scoring pipeline

Once the leaderboard has `promote_to_scorer` candidates, run them through the deterministic GhostLedger scorer. The Rust scorer lives at `src/rust/ghostledger/src/scorer.rs` — a Python mirror at `/tmp/ghostledger_scorer.py` provides the same logic for rapid prototyping.

### Scorer architecture (mirrors Rust scorer.rs)

ScoreInput fields: source_count, trade_count, tx_evidence_count, profitable_trade_count, early_entry_count, disciplined_exit_count, copyable_trade_count, crowded_trade_count, falsified_evidence_count, age_hours, outlier_profit_share, stale_wallet, noncopyable_wallet.

ScoreFields: evidence_quality (18%), repeatability (16%), copyability (14%), entry_quality (13%), exit_quality (10%), freshness (10%), anti_crowding (9%), falsification (6%), decay (4%).

Confidence caps (lowest wins):
- low_source_count (source < 2) → cap 50, fragile_edge
- low_trade_count (trades < 5) → cap 50, fragile_edge
- outlier_dependence (share > 0.6) → cap 60, fragile_edge
- stale_wallet (age > 48h) → cap 40, decayed_edge
- noncopyable_wallet (zero signer=true rows) → cap 45, noncopyable_edge

Classifications: monitorable_edge (≥70 uncapped), fragile_edge (≥45), dump_predictor (55, noncopyable with ≥4 exits across ≥2 tokens), noncopyable_edge, decayed_edge, rejected.

### Constructing ScoreInput from evidence

- trade_count = positive delta rows (buys/accumulations)
- tx_evidence_count = distinct tx_signatures across all events
- source_count = distinct sources
- profitable_trade_count = wallets with both buy AND sell events where total gained > total lost (rough heuristic)
- early_entry_count = min(trade_count, distinct_tokens) — buys in first few events per token
- disciplined_exit_count = negative delta rows (sells)
- copyable_trade_count = signer=true rows (wallet initiated the transaction)
- crowded_trade_count = trades in tokens with >10 unique buyers
- falsified_evidence_count = 0 (no falsification detection yet)
- age_hours = hours since most recent evidence
- stale_wallet = age > 48h
- noncopyable_wallet = no signer=true rows at all AND trade_count > 0

### Running the scorer

```bash
python3 /tmp/ghostledger_scorer.py
```

Output files:
- `/tmp/ghostledger-scored-wallets.json` — machine-readable with per-wallet scores, fields, classifications, input summaries
- `/tmp/ghostledger-scored-wallets.txt` — human-readable ranked table with detailed top-10 breakdown

### Automatic pipeline wiring

The full loop runs three chained stages on a 60-second cycle:

1. Hunter (PID persistent) → `/tmp/ghostledger-wallet-hunter.jsonl`
2. Leaderboard (every 60s) → `/tmp/ghostledger-leaderboard.json`
3. Scorer (every 60s, chained) → `/tmp/ghostledger-scored-wallets.json`

Start the combined leaderboard+scorer loop:

```bash
# Kill old leaderboard-only loop first
# Then start combined loop with Hermes background tracking:
terminal(background=true, command='while true; do python3 /tmp/ghostledger_leaderboard.py >/tmp/ghostledger-leaderboard.last.log 2>&1 && python3 /tmp/ghostledger_scorer.py >/tmp/ghostledger-scorer.last.log 2>&1; sleep 60; done')
```

Monitor live:
```bash
cat /tmp/ghostledger-scored-wallets.txt
watch -n 30 cat /tmp/ghostledger-scored-wallets.txt
```

### Dump predictor reclassification

Noncopyable wallets with >=4 disciplined exits across >=2 tokens are reclassified as `dump_predictor` (score bumped to 55). These wallets can't be copy-traded (they never sign transactions — likely MEV/program accounts), but their sell patterns are valuable as **early warning signals**: when they dump, the token typically collapses soon after.

The scorer applies this reclassification after initial scoring:
```python
for r in results:
    if r['classification'] == 'noncopyable_edge':
        exits = r['input_summary']['disciplined_exit_count']
        tokens = r['leaderboard_data']['token_count']
        if exits >= 4 and tokens >= 2:
            r['classification'] = 'dump_predictor'
            r['score'] = max(r['score'], 55)
```

Results are sorted: dump_predictors first (by exits desc), then by score desc.

### Key interpretation

- Dump predictors (55/100): noncopyable wallets with heavy cross-token sell patterns. Watch for sells = imminent dump on that token. Not copyable but highly predictive.
- Fragile wallets (50/100, capped by low_trade_count): copyable (signer=true), cross-token, fresh. Will promote to monitorable once they accumulate 5+ trades.
- Noncopyable wallets (45/100): zero signer=true rows. Likely MEV bots, LP programs, or router accounts. Not copyable, and not yet showing predictive dump patterns.
- Monitorable wallets (≥70 uncapped): none yet observed in early data. Requires sufficient trade count, multi-source evidence, and demonstrated entry/exit discipline.

## Insider detection engine

Once the scorer has classified wallets, run insider pattern detection against the raw evidence JSONL. This requires zero RPC calls — pure pattern analysis.

### Detection signals

1. **Delta fingerprint** (CRITICAL) — wallets buying identical token amounts on the same token. Two humans don't independently buy exactly 1,211,572.00000000 of the same memecoin. Same amount = same bot config = same operator. This is the strongest insider ring signal.

2. **Slot bundles** — 3+ wallets buying the same token in the same ~3-slot window (~1.2s on Solana). Organic buyers don't coordinate block timing.

3. **Pre-launch positioning** — 2+ wallets buying within 5 slots of a token's first appearance. Buying before public discovery = insider foreknowledge.

4. **Cross-token coordination rings** — two wallets overlapping on 2+ tokens. Independent traders don't independently discover the same obscure tokens.

5. **Entry-exit asymmetry** — wallets with high sell counts relative to buys, especially across 3+ tokens. Pure sellers who dump before price collapses. Ratio > 3.0 with sells across 3+ tokens is a strong exit-leader signal.

6. **Timing fingerprint** — wallets with identical slot-gap patterns on the same token. Same delays between buys = same scheduler = same bot.

### Running insider detection

```bash
python3 /tmp/ghostledger_insider_v2.py
```

Output:
- `/tmp/ghostledger-insider-report.json` — machine-readable signals with severity ratings
- `/tmp/ghostledger-insider-report.txt` — human-readable report

### Signal severity

- **CRITICAL**: delta fingerprint match or timing fingerprint match. Near-certainty of same operator controlling multiple wallets.
- **HIGH**: large bundles (5+ wallets), pre-launch clusters (4+ early buyers), coordination rings (3+ shared tokens).
- **MEDIUM**: smaller bundles (3-4 wallets), exit leaders (heavy sellers across tokens).

### Automatic pipeline (4-stage)

The full loop runs four chained stages on a 60-second cycle:

1. Hunter (persistent) → `/tmp/ghostledger-wallet-hunter.jsonl`
2. Leaderboard (every 60s) → `/tmp/ghostledger-leaderboard.json`
3. Scorer (every 60s, chained) → `/tmp/ghostledger-scored-wallets.json`
4. Insider v2 (every 60s, chained) → `/tmp/ghostledger-insider-report.json`

```bash
# Kill old loop first, then start 4-stage:
terminal(background=true, command='while true; do python3 /tmp/ghostledger_leaderboard.py >/tmp/ghostledger-leaderboard.last.log 2>&1 && python3 /tmp/ghostledger_scorer.py >/tmp/ghostledger-scorer.last.log 2>&1 && python3 /tmp/ghostledger_insider_v2.py >/tmp/ghostledger-insider.last.log 2>&1; sleep 60; done')
```

### Key finding: funding genealogy doesn't work on public RPC

Insider wallets on Solana typically operate through SPL token swaps, not direct SOL transfers. Funding genealogy (tracing SOL back to source) fails because:
- Wallets have zero SOL balance delta in their transactions
- All activity is through DEX routing (Raydium, PumpFun)
- Public RPC rate limits prevent deep historical tracing

Delta fingerprint catches what funding genealogy misses: operators using different wallet keys but the same position sizing logic.

## Paperclip integration

When operating as a Paperclip agent (company `e2c48c08-ce61-4e60-b19c-7b6c2cd36438`), create a Paperclip issue to track the pipeline. Use `curl` against `http://127.0.0.1:3101/api` for all Paperclip API calls (browser/curl from external tools cannot reach localhost). Include pipeline stage details, file paths, and current findings in the issue description. Assign to the active agent ID.

```bash
# Create tracking issue
curl -s -X POST "http://127.0.0.1:3101/api/companies/COMPANY_ID/issues" \
  -H "Content-Type: application/json" \
  -d '{"title": "GhostLedger Pipeline Status", "description": "...", "priority": "high", "status": "in_progress", "assigneeAgentId": "AGENT_ID"}'
```

## Ollama model troubleshooting (Paperclip agents)

If a Paperclip agent with `adapterType: hermes_local` is failing every heartbeat with "Adapter failed":
1. Check if the Ollama model specified in `adapterConfig.model` is actually pulled: `curl http://localhost:11434/api/tags`
2. Test it directly: `curl http://localhost:11434/api/generate -d '{"model":"MODEL","prompt":"Say OK","stream":false}'`
3. If missing, pull it: `ollama pull MODEL`
4. If corrupted blob, update Ollama first: `echo "PASSWORD" | sudo -S bash -c "curl -fsSL https://ollama.com/install.sh | sh"`
5. Update the agent config: `curl -s -X PATCH "http://127.0.0.1:3101/api/agents/AGENT_ID" -H "Content-Type: application/json" -d '{"adapterConfig":{"model":"WORKING_MODEL",...}}'`

## Promotion path

A temporary Python watcher/scorer is acceptable for emergency discovery, but production GhostLedger must move both into the Rust hot path and emit Redis envelopes. Preserve the AGENTS.md boundary: deterministic collection/scoring in Rust; TypeScript/control plane only monitors and configures.
