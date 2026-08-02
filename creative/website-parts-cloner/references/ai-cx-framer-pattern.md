# AI CX / Framer SaaS pattern (Lorikeet class)

Proven blank: `lorikeetcx/` in `aegntic/aesthetic-blanks` (source https://www.lorikeetcx.ai/).

## Recognition signals

- Marketing site built in **Framer** (`framerusercontent.com` scripts, `__framer-loading-spin`)
- **Lenis** present on most pages
- Optional **WebGL** canvases on home
- Product: AI support / concierge / automation for complex CX (fintech, health, etc.)
- Outcome or credit-based **pricing** (pay for resolutions, not seats)
- Heavy **customer stories** + **integrations** library + demo form
- Scroll timeline shows: absolute chips with scale/opacity, metric cards with y-translate, workflow node scale, ticket cards scale 0.7–0.9, fixed nav

## Structural routes to ship

| Route | Sections |
|-------|----------|
| `/` | hero, status chips stage, proof, metrics, anti-deflection compare, workflow nodes, ticket stack, testimonials, CTA |
| `/product` | concierge hero, omnichannel channels, coach teaser, quotes |
| `/product/coach` | ops agent hero, feature grid, ask/build/test/ship loop, quality |
| `/pricing` | incentives hero, Start/Scale/Enterprise, credit consumption table |
| `/integrations` | library grid by category |
| `/customer-stories` | filters + cards |
| `/customer-stories/[slug]` | outcome hero, metrics, body, quote, next |
| `/about` | mission, team |
| `/faq` | accordion + CTA |
| `/get-a-demo` | form + social proof (UI-only submit) |

Do **not** materialize every blog/glossary/integration deep link from the crawl. Cap stories at ~8 generic slots; integrations at ~12 category samples.

## Motion mapping

| Capture | PartMotion / UI |
|---------|-----------------|
| Floating chips "Payroll plan upgraded" etc. | `type="chips"` + CSS floaty; status chip PartTexts |
| 97% / 60% / 99% cards | `type="metric"` |
| Workflow matching / Triage ticket nodes | `type="nodes"` |
| Chat/Voice/Email "Ticket Resolved" cards | `type="stack"` |
| Fixed Product/Industries nav | sticky header + scroll blur (`{%motion:sticky-nav%}`) |
| Home canvas | gradient/WebGL stage placeholder (`{%motion:webgl-hero%}`) |
| Lenis | CSS smooth scroll; document real Lenis in AGENTS for brand pass |

Implementation note: chips/nodes/stack use `useScroll` + `useTransform` on a section ref. Always respect `prefers-reduced-motion` (disable transforms).

## Token defaults (sRGB starting point)

- paper `#FFFFFF`, ink `#0A0A0A`, muted `#5C5C5C`, soft `#F4F4F5`, line `#E8E8EA`
- accent purple-ish `#5B5CE2` (adjust from capture)
- hero clamp ~96px, h2 ~75px, metric ~72px

## Prompt hygiene

- No real customer brand names (Flex, Linktree, etc.) in previewText or prompts
- Metrics: keep *shape* (big % + short label + fictional attribution), not claimed real stats
- Pricing numbers are placeholders unless user supplies commercial terms

## Crawl tips specific to this class

- Same-origin may include alternate host typos (`lorikeet.ai` vs `lorikeetcx.ai`) — decide primary host from canonical
- Skip `.md` pricing dumps and other download URLs
- Home Framer pages often yield sparse DOM `section` counts; trust `textSamples` + motion timeline + screenshots more than section tree
