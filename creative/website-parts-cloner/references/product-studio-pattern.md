# Product-studio pattern (Wonder Makers class)

Use when capture shows a senior digital product studio: multi-route marketing site, services depth, awards, case studies, light/dark, fluid type system (often Astro/Next + Swiper).

## Typical IA

| Route | Job |
|-------|-----|
| `/` | Split dual-line hero, credibility strip, featured work, build pillars, services teaser, differentiators, stats, FAQ, collab footer |
| `/work` | Dual-line hero, sector marquee, project grid, awards mega list, sister-division CTA |
| `/services` | Full-stack hero, product pillars with tab bodies (value/advantage/tools/use-cases), numbered service catalog, process, engagement models, testimonials |
| `/about` | People/craft hero, stats, mission, team grid, values with poster slots, careers |
| `/case-studies/[slug]` | Title, context lede, meta grid (client/location/sector/year/timing), hero media, creative concept, media grid, quote, outcome, next |

Omit privacy/cookies from the blank unless requested. Still crawl them for graph completeness.

## Motion map (captured → PartMotion)

| Signal | PartMotion / UI |
|--------|-----------------|
| Duplicated headline lines + opacity 0 at rest | `type="split"` |
| `@keyframes marquee` translate3d(-100%) | `type="marquee"` |
| `@keyframes hello-in/out` | fade companions; note in AGENTS |
| Mega titles ~240px / clamp 12–15rem | `type="mega"` |
| Section opacity gated on scroll | `type="gate"` or `fade` |
| Light/Dark buttons | `dark` class on `<html>` + `{%part:theme-toggle%}` |
| Swiper team/testimonials | static grid; brand pass may reintroduce Swiper |
| WebGL canvas on home | document in design-tokens; optional later |

Ease commonly: `cubic-bezier(0.2, 0.6, 0.35, 1)` and quart `cubic-bezier(0.8, 0, 0.2, 1)`.

## Token notes

- Paper/ink neutrals (`#F6F6F6` / `#0A0A0A` class) + dark invert
- Fluid clamp scales from CSS vars (`--text-7xl`, `--navbar-height`, tracking `-0.058em`)
- Source faces (e.g. codec-pro) → system display stack in blank; note original face in tokens for brand pass

## Case study slots

Capture may list 15–25 real case URLs. Scaffold **12 generic** `project-01…12` slots with kind labels (Company Website, Web3 App, Immersive Website, …). Never ship original client names in titles/prompts.

## Ship checklist extras

- [ ] Theme toggle works (light default, dark class)
- [ ] Split heroes use `PartMotion type="split"` not plain fade
- [ ] Services page has real depth (not a single teaser)
- [ ] Black collab footer with form fields present
- [ ] PARTS_MANIFEST lists motion presets including split/mega/theme

Reference blank: `wondermakers/` on `aegntic/aesthetic-blanks`.
