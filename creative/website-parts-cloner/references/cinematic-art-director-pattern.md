# Cinematic art-director portfolio (Victor Furuya class)

Proven blank: `victorfuruya/` · Source: https://victorfuruya.com  
Capture: `_capture/victorfuruya/` + `nuances.json`

## Recognition signals

- **Satoshi** (or single geometric sans) everywhere; tight tracking on mega type
- **Lenis-class** smooth scroll shell (`lenis` class / fixed scroll wrapper)
- Full-bleed **B&W portrait hero** + centered **black plate** (role line + dual-line title + year mark e.g. `‘26`)
- Corner nav: name left · "Works, About, Reach out" opens **full-screen mega menu** (~96px labels)
- **Letter-split** headlines (Make It Last; Carve it / Into / Memory over portrait)
- Sticky **manifesto previews** (3 vertical stills) beside heavy manifesto type
- Full-bleed **work slider**: title left, zero-padded index right, cinematic cover
- **Carve triad**: left type · portrait plate · right type (mid word over image, mix-blend)
- Areas of focus as stacked mega disciplines; core values paragraph
- Footer: full-bleed atmosphere still + short imperative CTA
- Capture often **3 structural routes** only (`/`, `/works`, `/about`) — still multi-page, not a home stub

## Tokens (victorfuruya measured)

| Token | Value |
|-------|--------|
| base-100 | `#ffffff` |
| base-200 | `#3a3a3a` |
| base-300 / ink | `#0f0f0f` |
| ash | `#2f2f2f` |
| mist | `#939393` |
| font | Satoshi |
| menu mega | ~96px / weight 600 / tracking ~-3.36px |
| hero plate title | ~78px class display, weight ~650 |
| year mark | ~144px class |

## Motion DNA (document every component)

User asks for "full animation nuance and detail for every component" → ship a **motion table** in README + AGENTS + PARTS_MANIFEST.

| Zone | PartMotion / behavior |
|------|------------------------|
| Hero bleed image | `type="scale"` scroll ~1.45→1 (captured scale-down) |
| Hero plate title | `type="split"` dual-line overflow wipe |
| Full-screen menu | `type="mega"` large label enter |
| Manifesto lines | `type="stagger"` |
| Manifesto stills | sticky column layout (CSS), images static drop zones |
| Work slide | per-slide `fade` + client prev/next + dots |
| Carve L/R | `type="split"` |
| Carve mid | absolute over portrait (mix-blend-difference) |
| Focus list | `stagger` mega |
| Values / footer CTA | `fade` |
| Page scroll | optional `data-smooth="1"` Lenis approx |

Honesty: letter-split is **line wipe**, not per-glyph GSAP. Note in PARTS_MANIFEST.

## PartMotion types to support

Extend kit beyond agency defaults: `scale` | `split` | `mega` | `gate` | `fade` | `stagger` | `slide` | `mask`.

## Image style prompts (required for this class)

Every `PartImage` gets a **style-of-image** string (photographic grade + composition + role). Prefer:

```ts
// lib/work.ts or lib/image-style.ts
export const IMAGE_STYLE = {
  heroPortrait: "Full-bleed B&W fashion/portrait… role: atmospheric identity still",
  manifestoStill: "Vertical editorial 3:4… role: manifesto sticky preview",
  workSlide: "Full-bleed cinematic brand photo… role: case cover",
  aboutPortrait: "Centered B&W studio portrait… role: about plate",
  footerBleed: "Wide atmospheric curtain… role: closing field",
} as const;
```

- Empty zone shows truncated style text + toggle for full prompt
- Never hardcode source CDN URLs
- See `references/image-style-prompts.md`

## IA skeleton

| Path | Sections |
|------|----------|
| `/` | nav · hero bleed+plate · manifesto sticky · who/drives · work slider · carve memory · focus · values · footer bleed |
| `/works` | mega title · work slider · index list |
| `/about` | carve hero · manifesto · bio+gallery · focus · values · footer |

Generic work slots only (`project-01`…). Strip personal name from previews.

## Scaffold path

1. Pass-1: `python3 scripts/capture_site.py https://…/ slug 40`
2. Pass-2: `python3 scripts/deep_nuance.py https://…/ slug`
3. Rsync **`reformcollective/`** (or quality `victorfuruya/` once stable) → new slug — not a hand-rolled 4-file stub
4. Extend PartMotion with `scale`/`split`/`mega` if missing
5. Wire IMAGE_STYLE on every PartImage
6. Motion table in README/AGENTS
7. Build: `npm install --include=dev && env -u NODE_ENV npm run build`
8. Visual compare home/works/about to `_capture` screenshots

## Diff vs Aki letter-matrix class

| | Aki (`akicreate`) | Victor (`victorfuruya`) |
|--|-------------------|-------------------------|
| Hero | Letter matrix on paper | B&W bleed + black plate |
| Type | Tobias hot + Neue Montreal | Satoshi only |
| Works | 2-up slider pairs | Full-bleed title+index slides |
| Signature | Dual rails + talk footer | Carve triad + mega menu |
| Image prompts | Role ok | **Style+role required** |
