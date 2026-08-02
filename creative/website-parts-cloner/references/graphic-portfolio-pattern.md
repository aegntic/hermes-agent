# Graphic portfolio / letter-matrix pattern (Aki Create class)

Proven blank: `akicreate/` · Source class: https://akicreate.com (Awwwards nominee)
Pass-2 capture: `_capture/akicreate/nuances.json`

## Recognition signals

- Center mark nav: left label · geometric mark (※ / monogram ~24px) · right label
- **Letter matrix** hero: faint ghost keys + hot **serif** name (measured, not mega display)
- Dual **edge rails** (left inventory / right soft manifesto) + center mid-CTA
- Featured work as **horizontal pairs**, often inside a **Webflow slider** (3 dots + hairline prev/next)
- Case studies: meta row + numbered 01/02/03 + dual media on **tinted** section grounds
- Full-bleed **black footer** with second letter matrix (talk / create) + social column
- Optional vertical mint/teal "nominee / award" badge fixed on the right edge
- Stack fingerprint: Webflow + GSAP + ScrollTrigger + jQuery (common)

## Pass-2 measured tokens (akicreate)

| Token | Value |
|-------|--------|
| primary / paper | `#ffffff` |
| secondary / ink | `#050505` |
| tertiary / mist | `#c3c3c3` |
| quaternary / hot letters | `#313131` |
| about band | `#72a1c8` |
| body | PP Neue Montreal 16px / 24px line-height |
| letter hot | **Tobias** `clamp(42px, 43px, 44px)` weight 400 |
| nav mark ※ | 24px |
| gutter | ~17px |

Do **not** invent ~8vw hot letters when `bigType` / `--tobias-size` says ~43px.

## IA skeleton

| Path | Sections |
|------|----------|
| `/` | nav · letter-hero · edge-rails · works-slider (pairs) · talk-footer |
| `/about` | nav · letter-hero · edge-rails · tinted bio-band (what I do + loves + portrait) · talk-footer |
| `/work/[slug]` | minimal nav · case-meta · section×3 (heading + body + dual media on tint) · next/prev pair · talk-footer |

Capture size is often small (home + about + 4–8 cases). Use generic slugs `project-01`…; never ship personal or client names as preview copy.

## Parts to implement

- `LetterGrid` / `TalkGrid` — CSS grid 5-col matrix; `.ghost` / `.hot` / `.invert`; hot uses Tobias size + `#313131`
- `EdgeRails` — 3-col: left specialties, center CTA, right manifesto
- `WorkSlider` — slides of two cards; dots (`w-slider-dot` class intent) + prev/next hairline arrows
- `WorkPair` / `WorkCard` — title + category + `PartImage`
- `PartFooter` — black ground, invert matrix, email/social, invite line, year
- Case template — meta grid + tinted dual media blocks

## Motion

| Signal | Reconstruction |
|--------|----------------|
| Hero matrix | `PartMotion type="fade"` on load |
| Soft hero Y shift on scroll | document as `{%motion:hero-parallax%}`; approximate OK |
| Works | **client slider** when dots present; static 2-up only if no slider chrome |
| Footer matrix | static invert; no loop needed |
| GSAP/ScrollTrigger | approximate; note honesty in PARTS_MANIFEST |

## Scaffold path

1. Pass-1: `python3 scripts/capture_site.py https://akicreate.com/ akicreate 30`
2. Pass-2: `python3 scripts/deep_nuance.py https://akicreate.com/ akicreate`
3. Rsync `akicreate/` (or `alitwotimes/` if first of class) → new slug
4. Rewrite tokens from `nuances.json`; letter grid at measured size; works **slider** if dots present
5. Generic case slots only; strip capture personal strings from previewText
6. `npm install --include=dev && env -u NODE_ENV npm run build`

## Studio handoff

If user also wants the collection showcase on this DNA, restyle `studio/`:
same letter grid / rails / **slider** catalog / black footer; advantages are interactive demos;
cards link to `/blank/[slug]`. See `references/studio-showcase.md`.
