# Edge Scoring + Risk Guardian Patterns

Session 2026-05-03. Added to polymarket-auto at `src/lib/edge-scorer.ts`, `src/lib/risk-guardian.ts`, `src/app/api/edge-score/route.ts`.

---

## Edge Scorer Architecture

The scorer sits between the data layer (`polymarket-api.ts`) and the execution layer (`trading-service.ts`). It does NOT duplicate either.

```
polymarket-api.ts  →  edge-scorer.ts  →  risk-guardian.ts  →  trading-service.ts
   (raw data)        (scores + signals)    (pre-trade gate)      (execution)
```

### Signal Fusion Pattern

Each signal is normalized to 0-1 before being passed to Grok:

```typescript
// Volume surge — sigmoid normalization (midpoint k=50000)
function calcVolumeSurge(volume: number): number {
  if (volume <= 0) return 0
  const k = 50000
  return 1 / (1 + Math.exp(-(volume - k) / k))
}

// Liquidity depth — same sigmoid (midpoint k=25000)
function calcLiquidityDepth(liquidity: number): number {
  if (liquidity <= 0) return 0
  const k = 25000
  return 1 / (1 + Math.exp(-(liquidity - k) / k))
}
```

### Grok Prompt for Structured Output

```typescript
const prompt = `You are a Polymarket edge analyst. Score this market.

Market: ${market.question}
Current YES price: ${yesPrice}

Quantitative signals (0-1 scale):
- Price momentum: ${signals.priceMomentum}
- Volume surge: ${signals.volumeSurge}
- Wallet conviction: ${signals.walletConviction}
- Liquidity depth: ${signals.liquidityDepth}

Respond in this exact format:
TRUE_PROB: 0.XX
CONFIDENCE: XX
REASONING: ...`
```

Temperature 0.2 (not 0.3 — edge scoring needs consistency).

### Kelly Sizing Inside Scorer

```typescript
function calcKelly(trueProb: number, yesPrice: number): number {
  if (yesPrice <= 0 || yesPrice >= 1) return 0
  const b = (1 / yesPrice) - 1  // net odds
  const q = 1 - trueProb
  const kelly = (b * trueProb - q) / b
  return Math.max(0, Math.min(kelly, 1))
}

// Use quarter-Kelly for position sizing
const quarterKelly = fullKelly * 0.25
```

### Batch Scoring (rate-limit safe)

```typescript
export async function scoreTopMarkets(limit = 20): Promise<MarketEdgeScore[]> {
  const rawMarkets = await fetchMarkets({ limit, active: true })
  // Sequential — NOT Promise.all — to avoid xAI rate limits
  for (const market of validMarkets) {
    const score = await scoreMarket(market)
    scores.push(score)
  }
  return scores.sort((a, b) => Math.abs(b.edgeBps) - Math.abs(a.edgeBps))
}
```

---

## Risk Guardian Pattern

6 checks, each returns a reason string if failed. Empty reasons = allowed.

```typescript
export async function runRiskChecks(
  score: MarketEdgeScore,
  capitalBase: number = 25,
  config: RiskConfig = DEFAULT_RISK_CONFIG
): Promise<RiskCheckResult> {
  const reasons: string[] = []
  const warnings: string[] = []
  let adjustedSize = score.suggestedSizeUSD

  // 1. Confidence gate
  if (score.confidence < config.minConfidence) reasons.push(...)
  // 2. Edge threshold
  if (Math.abs(score.edgeBps) < config.minEdgeBps) reasons.push(...)
  // 3. Position size cap (adjusts down, doesn't block)
  // 4. Daily loss check (DB query)
  // 5. Cooldown per market (DB query)
  // 6. Category concentration (DB query + adjust down)

  return { allowed: reasons.length === 0, reasons, warnings, adjustedSizeUSD }
}
```

### Configurable Defaults

```typescript
export const DEFAULT_RISK_CONFIG: RiskConfig = {
  maxDailyLossPct: 5,      // % of capital
  maxDrawdownPct: 15,      // % from peak
  maxPositionPct: 10,      // % per trade
  maxCategoryPct: 30,      // % in one category
  minConfidence: 60,       // 0-100
  minEdgeBps: 500,         // 500 = 5% edge minimum
  cooldownMinutes: 30,     // between trades on same market
}
```

---

## Edge Score API Route

```
GET /api/edge-score?limit=20&minEdge=500&risk=true
```

Returns:
```json
{
  "timestamp": "...",
  "scoredMarkets": 20,
  "opportunitiesAboveThreshold": 5,
  "avgEdgeBps": 800,
  "actionableCount": 3,
  "riskApprovedCount": 2,
  "model": "grok-4.20",
  "config": { "minEdgeBps": 500, "riskChecks": true },
  "scores": [...]
}
```

---

## Type Gotchas

- `PolymarketMarket.outcomePrices` is `string | string[]` — wrap with `Array.isArray()` before using as array
- `edgeBps` is in basis points (500 = 5% edge), not percentage
- `confidence` is 0-100 integer, not 0-1 float
