# Session note — quality bar (2026-07)

User rejection signal (literal): IA-only shipping without real visual quality was
"bottom of the barrel" / "not very good" — stacks of bad spacing, overlapping
titles/images, inconsistent menu/footer. Demand: design skills + visual QA before
claiming the branch is worthy.

## What fixed it (order)

1. Kill loader + GSAP split/clip traps (blank home while DOM had copy)
2. Unify chrome: dark MENU pill + marquee footer on home AND generator shell
3. Service stack relative vertical (not absolute 5-card pile)
4. P1 collisions: hero/CTA text-image, intro bloat, unique aedex thumb, heading dedupe
5. Hard refresh preview on **built dist**; branch-only until approve

## User product stance

- aedex = primary focus (not Audits)
- Person brand teal `#00b39f` on aegntic.ai; aedex electric `#1fb6ff` only in product moments
- Full IA on `feat/anti-dilution-aedex-focus` (or similar) until explicit merge

## Do not regress

- SPA catch-all in `_redirects`
- Dual Research+Blog indexes
- Shipping without a shot showing dark menu + visible hero H1
