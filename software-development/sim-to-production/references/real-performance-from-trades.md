# Real Performance Data from Trade History

## Problem

A `/api/performance` route was generating fake exponential growth:

```ts
// FAKE — do not do this
const startCapital = 25
const endCapital = 4237
const growthRate = Math.log(endCapital / startCapital)
for (let i = 0; i < totalPoints; i++) {
  const t = i / (totalPoints - 1)
  let capital = startCapital * Math.exp(growthRate * t)
  const noise = Math.sin(i * 0.7) * 0.05 + ...
  capital = capital * (1 + noise)
}
```

This produces a hardcoded curve from $25 to $4237 regardless of actual trades.

## Solution

Build the performance series from real `Trade` PnL in the database:

```ts
const agentState = await db.agentState.findFirst({ orderBy: { updatedAt: 'desc' } })
const trades = await db.trade.findMany({
  orderBy: { createdAt: 'asc' },
  select: { pnl: true, createdAt: true },
})

let runningCapital = agentState?.capitalBase ?? 0
const points = [{
  timestamp: trades[0].createdAt.toISOString(),
  capital: runningCapital,
  trades: 0,
  drawdown: 0,
}]

for (let i = 0; i < trades.length; i++) {
  runningCapital += trades[i].pnl ?? 0
  points.push({
    timestamp: trades[i].createdAt.toISOString(),
    capital: parseFloat(runningCapital.toFixed(2)),
    trades: i + 1,
    drawdown: ...,
  })
}

return NextResponse.json({ series: points, summary: { ... } })
```

## Key Pitfalls

- Don't hardcode `endCapital` or `MILESTONES` arrays in chart components
- Don't use `Math.exp()`, `Math.sin()`, `Math.random()` for business data in API routes
- Chart component must handle both old array format and new `{series, summary}` format during migration
- Compute drawdown relative to peak, not relative to start
- Empty state: show "No trade data yet" when no trades exist
