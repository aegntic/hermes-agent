# Mock Data Detection Patterns

## What to Search For

When auditing a Next.js app for fake data, search across all `src/` files:

```bash
# PRNGs and seeded random
grep -r "mulberry32\|seededRandom\|seeded_prng" src/

# Hardcoded growth curves
grep -r "Math.exp.*growth\|Math.log.*endCapital\|startCapital.*endCapital" src/

# Fake time series generation
grep -r "for.*i.*0.*totalPoints\|interval.*hours.*3600" src/

# Hardcoded milestone arrays
grep -r "MILESTONES\|milestone.*capital.*label" src/

# Simulation flags
grep -r "simulationActive\|simulation.*=.*true\|isSimulation" src/

# Mock arrays in API routes
grep -r "const data = \[\]\|const mock\|const fake\|const demo" src/app/api/

# Visual demo effects (MatrixRain, scanlines, glow dividers)
grep -r "MatrixRain\|scanline-overlay\|grid-pattern-overlay\|glow-divider\|header-gradient-line" src/

# Hardcoded stats in footers
grep -r "wallets scanned\|edge traders identified\|trades executed" src/
```

## Common Patterns Found

### Exponential Growth Curve (Performance API)
```ts
// FAKE — do not use
const startCapital = 25
const endCapital = 4237
const growthRate = Math.log(endCapital / startCapital)
for (let i = 0; i < totalPoints; i++) {
  const t = i / (totalPoints - 1)
  let capital = startCapital * Math.exp(growthRate * t)
  const noise = Math.sin(i * 0.7) * 0.05 + Math.sin(i * 1.3) * 0.03
  capital = capital * (1 + noise)
}
```

### Seeded PRNG (Dashboard Components)
```ts
// FAKE — do not use
function mulberry32(a: number) {
  return function() {
    a |= 0; a = a + 0x6D2B79F5 | 0
    let t = Math.imul(a ^ a >>> 15, 1 | a)
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t
    return ((t ^ t >>> 14) >>> 0) / 4294967296
  }
}
const seededRandom = mulberry32(12345)
// Then: seededRandom() * range + offset
```

### Stale Database Seed Data

Even after deleting `prisma/seed.ts`, old data persists in `dev.db`. Check API responses:

```bash
curl -s http://localhost:3000/api/agent | python3 -m json.tool
```

**Red flags:**
- `currentCapital` is dramatically higher than `capitalBase` (e.g., 4237 vs 25)
- `totalPnl` is a round number like 4212
- `winRate` is suspiciously precise (0.787)
- `sharpeRatio` is too clean (3.24)
- Exactly 15 wallets, 12 markets, 55 trades, 10 news events

**Fix:** Clear all tables:
```bash
npx tsx -e "
const { PrismaClient } = require('@prisma/client');
const db = new PrismaClient();
async function main() {
  await db.agentDecision.deleteMany();
  await db.trade.deleteMany();
  await db.newsEvent.deleteMany();
  await db.market.deleteMany();
  await db.wallet.deleteMany();
  await db.agentState.deleteMany();
  await db.connectedWallet.deleteMany();
  console.log('Database cleared');
}
main().finally(() => db.\$disconnect());
"
```

### Visual Demo Effects to Remove

Before production, remove these visual gimmicks:
- `MatrixRain` component (animated background)
- `scanline-overlay` CSS class (CRT scanline effect)
- `grid-pattern-overlay` CSS class (background grid)
- `glow-divider` decorative divs between sections
- `header-gradient-line` decorative elements
- Hardcoded milestone reference lines in charts (2x, 10x, 50x, 169x)
- Fake stats in footers ("10,000 wallets scanned · 7 edge traders identified")

## Real Data Replacement Pattern

For performance/time-series data, always derive from actual database records:

```ts
// REAL — build from DB
const trades = await db.trade.findMany({ orderBy: { createdAt: 'asc' } })
let runningCapital = capitalBase
const points = []
for (const trade of trades) {
  runningCapital += (trade.pnl ?? 0)
  points.push({ timestamp: trade.createdAt, capital: runningCapital })
}
```
