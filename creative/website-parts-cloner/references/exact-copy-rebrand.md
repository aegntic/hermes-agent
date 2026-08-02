# Exact-copy brand rebrand

**Class:** take aesthetic blank A, apply brand site B copy with zero paraphrase.

**Proven instance:** lorikeetcx blank layout + https://apacai.ai/ copy → project at `/home/ae/AE/03_Vault/apacai-site` (2026-07-15).

## Intent

User says variants of:

- "use X aesthetics but apply Y"
- "never change copy / slight text change is not ok"
- "only free edit is applying brand to the new layout"

This is **not** a new aesthetic blank. Do not ship under `aegntic/aesthetic-blanks` as a stripped template. Ship as its own Next app.

## Decision matrix

| Need | Path |
|------|------|
| Reusable generic template | Blank mode → aesthetic-blanks |
| Live brand site with locked legal/marketing strings | Exact-copy rebrand → separate project |
| Both (blank then brand) | Blank first if missing; then rebrand from blank |

## Minimal file shape

```
<brand-site>/
  lib/copy.ts              # ALL marketing strings, exact
  lib/design-tokens.ts     # from blank A (colors/type/motion)
  lib/site-graph.ts        # brand B routes
  components/parts/*       # PartMotion/PartNav/PartSection from blank
  app/...                  # brand IA routes only
  AGENTS.md                # copy-lock + dual sources
  _capture/copy_bank.json  # CloakBrowser extract (gitignored)
```

## Copy bank extract (minimum)

Per URL:

- `title`, `h1[]`, `bodyText`, `nav[]`, `blocks[{tag,text,href}]`

Home video heroes often only yield a tagline (e.g. "Leaders in Simplifying AI"). Body for hero/proof can use **other pages' exact paragraphs** from the same domain (About, partnerships). Still locked strings — re-slotted, not rewritten.

## Route remap example (APACAI)

Blank lorikeet routes (`/product`, `/pricing`, `/integrations`, `/customer-stories`, `/get-a-demo`, …) → drop.

Brand routes:

| Path | Content source |
|------|----------------|
| `/` | Home tagline + about metrics/ecosystem + case teaser |
| `/scotty-ai`, `/gofigr`, `/qjumpers`, `/iqleveraged` | Partner pages |
| `/about-us`, `/our-team`, `/contact-us` | Company |
| `/case-studies/post-nl`, `/case-studies/actiefwerkt` | Cases |

## Cleanup that prevented build fails

After deleting blank routes:

1. Remove `components/parts/StoryCard.tsx` if it imported `@/lib/content`
2. Drop `export * from "./StoryCard"` in `components/parts/index.ts`
3. Delete `lib/content.ts` if unused
4. No `onSubmit` on Server Components contact forms — `action="#"` or client form

## Motion keep-list (lorikeet class)

Keep even when copy changes:

- sticky blur nav
- floating chips
- metric y-enter
- workflow nodes scale
- card/stack scale
- soft gradient hero stage

Fill chips/nodes with **brand-real** labels (partner names, product names from capture), never lorikeet placeholder chips ("Payroll plan upgraded") unless those strings exist on brand B.

## Media harvest (mandatory when user says logos/images missing)

Blank `PartImage` upload zones are **not** a finished rebrand. After copy lands, harvest brand B media via CloakBrowser and wire real assets.

### Harvest

1. Crawl structural brand pages; collect `img` (src/currentSrc/data-src), `srcset`, video+poster, CSS `background-image` url(), favicons, `og:image`.
2. Download same-origin / CDN media into `public/media/` (local files, not hotlinks).
3. Write `_capture` or `lib/media-manifest.json` with src→local map.
4. Curate `lib/media.ts` — best asset per role (largest clean file wins for logos/headshots).

### Wire

| Slot | Asset class |
|------|-------------|
| Nav / footer wordmark | logo PNG/SVG (transparent) |
| Home hero | poster + optional loop video; mark/wordmark/tagline art |
| Floating chips / partner grid | partner glass wordmarks or logos |
| Team / contact people | headshots keyed by exact name from copy bank |
| Partner / case heroes | product screenshots, client logos, quotee photos |

Prefer plain `<img>` / `BrandImg` with `src` from `/media/...`. Do **not** leave `PartImage` drop-zones as the only visual for a brand ship.

### Pitfalls

- Video-led home: still harvest poster + mark/wordmark from DOM/meta even if bodyText is sparse.
- Prefer one curated path per role over wiring every harvest duplicate (`-x2`, responsive variants).
- Rebuild/hard-refresh after large `public/media` drops; mid-HMR can 500 until clean compile.
- Git: keep huge mp4 if hero needs it; otherwise poster-only is fine for ship size.

## Acceptance

- Grep for blank brand names (e.g. Lorikeet, Concierge placeholders) → zero in user-facing UI
- Spot-check 5 strings against live site or `copy_bank.json` character match
- Nav shows brand logo image (not text-only mark) when logo exists on brand site
- Home + key partner/case pages have real images (not only dashed PartImage placeholders)
- `env -u NODE_ENV npm run build` green
