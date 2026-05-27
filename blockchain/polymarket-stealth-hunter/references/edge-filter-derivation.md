# Edge Detection Filter Derivation
## Session 2026-05-08 — 500-market live scan

Initial scan with naive filter (volume < $100k, deviation > 0.25, no price range):
- 169 obscure markets found
- 155 flagged as HIGH edge
- 9 MEDIUM edge
- Reality: 153 false positives

**Root cause:** Most low-volume markets have extreme prices (0.002 yes) because they're long-shot bets with consensus "no." 99.8% no on "Tom Hardy as next Bond" isn't edge — it's correct pricing with low liquidity.

**Fix — price range filter:**
Only flag as edge if price is between 0.10 and 0.90. This excludes extreme long-shots while keeping genuinely controversial markets.

After filter:
- 9 HIGH edge (genuine info asymmetry)
- 7 MEDIUM edge  
- 153 noise (filtered out)

**Resulting genuine signals (May 8 2026):**
| Market | Volume | Yes | Deviation | Category |
|--------|--------|-----|-----------|----------|
| Arsenal 2nd EPL | $91,867 | 20.0% | ±30% | sports_niche |
| Sevilla relegated | $15,352 | 19.0% | ±31% | sports_niche |
| Mallorca relegated | $8,112 | 13.7% | ±36% | sports_niche |
| Valencia relegated | $1,996 | 15.0% | ±35% | sports_niche |
| Nottm Forest relegated | $58,335 | 12.5% | ±38% | sports_niche |
| Leeds relegated | $85,730 | 18.5% | ±32% | sports_niche |

**Category keyword tuning:**
Initial keywords were too narrow — 167/169 markets fell into "other." Improved keywords (session 2026-05-08) include Polymarket-specific patterns: "relegat", "qualify", "championship", "league", "ceasefire", "tariff", "sentence", "prison", "verdict".

**Volume distribution insight:**
From 500 markets fetched via Gamma API default sort:
- 94% > $500k volume (mainstream)
- 4% $100k-$500k
- 2% $50k-$100k (our obscure sweet spot)
- 0% < $50k (dead or not surfaced by default sort)

Obscure edge is genuinely scarce. The Gamma API default sort may bias toward active markets — use ascending volume sort or deeper pagination for more obscure coverage.
