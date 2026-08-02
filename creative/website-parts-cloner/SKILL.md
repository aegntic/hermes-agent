---
name: website-parts-cloner
description: "Turn a live public site into an isolated aesthetic-blanks template OR rebrand a blank with exact third-party copy: CloakBrowser full-depth capture, semantic {%part%} Next.js wireframe, motion reverse-engineering. Triggers: aesthetic-blanks, parts-clone, website-parts-cloner, consume site for templates, 'use X aesthetics apply Y copy', brand rebrand, exact copy only."
---

# Website Parts Cloner

Produce **agent-ready aesthetic blanks** for `github.com/aegntic/aesthetic-blanks`, **or** a **branded site** that reuses a blank's layout/motion with **verbatim** brand copy.

| Mode | Output | Core rule |
|------|--------|-----------|
| **Blank** (default) | Top-level folder in `aesthetic-blanks` | Analyze, don't copy. Strip brand/copy/assets. Keep layout + motion + IA. |
| **Exact-copy rebrand** | Separate project (not a blank) | Layout/motion from blank A. Every string from brand site B is locked. Never paraphrase. |

## When to use

- User pastes a URL for aesthetic-blanks / parts-clone
- "generic consume more sites for templates"
- Multi-page full-depth + animation detail requests
- Expanding `aegntic/aesthetic-blanks` with a new top-level folder
- brand rebrand onto an existing blank / exact copy only
- add URL then USE it for the collection showcase (grids + live edit + export $$)

## Hard constraints

1. **Browser:** CloakBrowser only (`from cloakbrowser import launch` or async persistent context + cloak binary). Never raw Playwright launch or Hermes `browser_*` for the crawl.
2. **Output shape:** Self-contained Next.js App Router project (zero monorepo deps), same class as `alitwotimes/` and `reformcollective/`.
3. **No original assets:** PartImage upload zones only; no Mux/CDN hardcodes from the source.
4. **Ship path:** Top-level folder under aesthetic-blanks → commit + push `main`. Capture scratch stays gitignored (`_capture/`, `_capture_*.py`).
5. **Quality bar (user-enforced):** New blanks must match the **depth of `reformcollective` / `wondermakers` / `lorikeetcx`**, not a thin shell. If the user says the blank is "not even close", "scrap it", or "try again" on quality — **wipe and rebuild from a quality kit**. Do not patch a stub.

### Quality bar definition

A shippable blank is **not** done when routes merely exist. Compare to reform/wonder before claiming success:

| Required | Thin stub (FAIL) | Quality blank (PASS) |
|----------|------------------|----------------------|
| Parts kit | Invented 3–4 thin components | Full kit rsynced: PartText + PartImage + PartMotion (`mask`/`fade`/`stagger`/…) + PartSection + domain cards |
| PartText | Short labels only | **Every meaningful text node** has role + original nuance + chunk size + tone + avoid + "Return only …" |
| Routes | Home-only or half-filled pages | Full structural IA from capture (`site-graph.ts`); multi-page when source is multi-page |
| Tokens | Guessed hex / huge display | Pass-2 measured CSS vars + fonts when available |
| Motion | One fade | Documented DNA + correct types (slider when dots; mask when wipe; etc.) |
| Docs | Minimal README | `PARTS_MANIFEST` (designTokens, notes) + `AGENTS.md` + `prompts/README.md` |
| Build | Sometimes green | `npm install --include=dev && env -u NODE_ENV npm run build` green |

### Scrap-and-rebuild protocol (quality reject)

When user rejects quality (exact class of feedback: "not even close to previous captures", "scrap it", "try again"):

1. **Stop patching** the thin folder. Patches on a stub never reach reform quality.
2. `rm -rf <slug>` (keep `_capture/<slug>/` artifacts).
3. `rsync -a --exclude node_modules --exclude .next` from the **closest quality blank**:
   - Need multi-page case depth / full PartMotion → `reformcollective/`
   - Need product-studio IA → `wondermakers/`
   - Need Framer SaaS → `lorikeetcx/`
   - Need letter-matrix graphic portfolio and `akicreate/` already quality → `akicreate/`
4. Rewrite package name, tokens, routes, pages, nav/footer for target IA. Delete leftover source routes.
5. Pass-2 nuances if not already measured. Wire tokens + slider/matrix from data.
6. Build green + visual check vs capture screenshots before presenting again.

Proven: akicreate thin passes 1–2 rejected → wipe → rsync `reformcollective` → Aki DNA rewrite → pass 3 accepted depth.

## Pipeline (do not skip)

### 1. Prep repo

```bash
# Prefer existing local clone
# /home/ae/AE/03_Vault/aesthetic-blanks  (common)
# else: git clone https://github.com/aegntic/aesthetic-blanks.git
```

Canonical prior blanks (copy kit from here, do not invent a new part system):

| Blank | Archetype |
|-------|-----------|
| `alitwotimes/` | Single-subject director portfolio, dark cinematic |
| `akicreate/` | Graphic portfolio — letter-matrix hero, dual rails, paired works, black talk footer (Awwwards nominee class) |
| `reformcollective/` | Multi-page digital agency (work/case/about/program/contact) |
| `wondermakers/` | Multi-page digital product studio (split heroes, services depth, light/dark, black collab footer) |
| `lorikeetcx/` | Multi-page AI CX / SaaS product (Framer+Lenis scroll DNA: chips, metrics, workflow nodes, ticket stacks) |
| `victorfuruya/` | Cinematic multidisciplinary designer — Satoshi, Lenis shell, B&W hero plate, letter-split, full-bleed work slides, carve triad, **image style prompts** |
| `studio/` | **Product** (not a blank) — collection catalog on blank DNA + multi-page live edit + paid export |

### 1b. Verify liveness BEFORE capture (cheap, saves a wasted crawl)

Some "live" URLs are parked/expired domains with ZERO cloneable content. A full-depth
capture of a parking page produces only "is available on GoDaddy Auctions" + disclaimer —
nothing to scaffold. Always eyeball liveness first:

```bash
python3 -c "
from cloakbrowser import launch
b = launch(headless=True, humanize=True)
p = b.new_page()
p.goto('<url>', wait_until='domcontentloaded', timeout=45000)
p.wait_for_timeout(3000)
t = p.inner_text('body') or ''
print('TITLE:', p.title())
print('BODY:', t[:1500])
b.close()
"
```

**Abort + tell the user** if body text matches a parking signal:
`available on GoDaddy Auctions`, `Buy this domain`, `Domain for sale`, `Parked by`,
`This domain is for sale`, `Sedo` / `Dan.com` / `Afternic` disclaimer.

Offer a **Wayback Machine** fallback:
`https://web.archive.org/web/2024/https://<url>/` — re-run capture against a dated snapshot
if a non-parked version was archived. Never scaffold a parking page into a blank.

See `references/parked-domain-detection.md`.

### 2. Full-depth capture (CloakBrowser)

Goals: site graph, per-page sections/text hierarchy, media inventory, design tokens (CSS vars), motion signals (Lenis/GSAP/CSS keyframes/animEls), scroll samples.

- Crawl same-origin only, skip static asset URLs
- Desktop + mobile screenshots per page
- Scroll full page to wake lazy media
- Motion deep-dive on home (sample scroll % → opacity/transform inventory)
- Write: `_capture/<slug>/{summary,pages,ia,graph,motion-timeline}.json` + screenshots

```bash
python3 scripts/capture_site.py https://example.com/ slug 30
# → _capture/<slug>/{summary,pages,ia,graph,motion-timeline}.json + screenshots/
```

See `scripts/capture_site.py`. See `references/capture-fields.md`.

### 2b. Pass-2 nuance capture ("full detail" / second attempt / match tokens)

Pass-1 often misses measured type sizes, CSS var map, stack fingerprint, and carousel chrome. Before locking tokens:

```bash
python3 scripts/deep_nuance.py https://example.com/ slug
# → _capture/<slug>/nuances.json
```

| Field | Why |
|-------|-----|
| `fonts` + `bigType[].fontSize` | Hot cells may be **~43px Tobias**, not 8vw mega type — measure, do not guess from screenshots alone |
| `cssVars` (`--color--*`, `--tobias-size`) | Exact paper/ink/about hex (akicreate about `#72a1c8`) |
| `libs` / script src | Webflow + GSAP + ScrollTrigger + jQuery vs Framer/Lenis |
| `animEls` / `w-slider-dot` | Works as **slider** (3 dots + prev/next), not only a static pair stack |
| scroll samples | Soft matrix Y / IX intents → honesty note in PARTS_MANIFEST |

User "second attempt capture nuances" → pass-2 required.

### 3. IA + motion synthesis

From capture, decide:

- **Page set** (only routes that are structural, not every blog/legal page)
- **Archetype** (portfolio / agency / product / editorial …)
- **Token map** (sRGB approx if source uses Display-P3)
- **Motion presets** → `PartMotion` types: `mask` | `split` | `stagger` | `fade` | `slide` | `marquee` | `mega` | `gate` | `scale` | `chips` | `metric` | `nodes` | `stack`
  - Prefer `split` when capture shows duplicated dual-line headlines (Wonder Makers) **or** letter-split plate titles (Victor: Make It / Last)
  - Prefer `mega` for clamp mega titles (~96px menu or 200–240px section labels)
  - Prefer `scale` when full-bleed hero image scales on scroll (~1.5→1 Victor class)
  - Prefer `gate` for scroll-gated section opacity
  - Prefer scroll-linked Framer types when capture is Framer+Lenis SaaS (Lorikeet class):
    - `chips` — floating status cards scale/opacity via `useScroll`
    - `metric` — big % cards y-enter
    - `nodes` — workflow tool labels scale mid-scroll
    - `stack` — resolved ticket cards scale ~0.7→1
  - User "full animation nuance … every component" → ship a **per-component motion table** in README + AGENTS + PARTS_MANIFEST (not one global fade)

### 4. Scaffold blank

Slug = short hostname label (`reformcollective`, not full domain).

Required files:

```
<slug>/
  package.json                 # name: parts-clone-<slug>
  next.config.mjs              # prefer .mjs (avoids TS bootstrap pain)
  tsconfig.json
  postcss.config.mjs
  tailwind.config.ts
  app/layout.tsx
  app/globals.css              # design-mode [data-design=true] overlays
  app/page.tsx                 # + real multi-route tree as needed
  components/parts/            # PartText, PartImage, PartMotion, PartSection, …
  lib/design-tokens.ts
  lib/site-graph.ts
  PARTS_MANIFEST.json
  AGENTS.md
  README.md
  prompts/README.md
```

**Part conventions**

- IDs: `{%part:…%}` for structure/text/media; `{%motion:…%}` for animation
- `PartText`: `prompt` preserves chunk size, tone, forbidden generics; `previewText` is placeholder only
- `PartImage`: drag/drop upload; placeholder describes **style + role** (photographic grade + composition + layout role), not brand; shared `IMAGE_STYLE` bank when cinematic/art-director — see `references/image-style-prompts.md`
- Design mode: `?design=1` → `data-design="true"` on `<html>`

Fast scaffold: `rsync -a --exclude node_modules --exclude .next` closest archetype → new slug, then rewrite pages/tokens (do not invent a new Part* kit).

| Capture looks like | Rsync from |
|--------------------|------------|
| Director / dark cinematic | `alitwotimes` |
| Letter-matrix graphic portfolio (Aki class) | `akicreate` if already quality; else **`reformcollective`** then rewrite to Aki IA (thin kits get rejected) |
| Cinematic art-director / Satoshi / hero plate (Victor class) | quality `victorfuruya/` or **`reformcollective`** + extend PartMotion `scale`/`split`/`mega` + IMAGE_STYLE bank |
| Multi-page agency | `reformcollective` |
| Product studio / services depth | `wondermakers` |
| AI CX / Framer SaaS | `lorikeetcx` |
| After user quality reject | wipe slug; rsync table above; see `references/quality-bar-and-scrap.md` |


**Scaffold tips that unblocked multi-blank shipping:**

- Prefer `next.config.mjs` with explicit `@` webpack alias + `outputFileTracingRoot` set to the blank dir when parent lockfiles confuse Next.
- `tsconfig.json` needs `"baseUrl": "."` with `"paths": { "@/*": ["./*"] }`.
- Delete leftover routes from the rsync source (e.g. drop `app/contact` when IA has none).
- Next 15: `params` is often `Promise<{ slug }>` — `await params`, then `const project = found` after `notFound()`.
- Crawl: skip URLs ending in `.md` / download-triggering assets (`Page.goto: Download is starting`).

### 5. Verify + live preview

```bash
cd <slug>
# Critical when shell has NODE_ENV=production (common on this host):
npm install --include=dev
# Unset NODE_ENV for build — NODE_ENV=development breaks Next prerender
# with: <Html> should not be imported outside of pages/_document
env -u NODE_ENV npm run build
```

Must green. Fix types before push.

Live preview (`show me live preview`):

```bash
# After production build, .next may be prod-shaped while shell has NODE_ENV=production
# → GET / 500 ENOENT .../.next/required-server-files.json
rm -rf .next
# free port if old next-server still bound (kill parent npm alone may leave child)
env -u NODE_ENV npm run dev   # studio often :3410, blank often :3411
# CloakBrowser full-page/viewport screenshots when CDP/browser_* unavailable
```

- Without `--include=dev`, Tailwind/PostCSS/TypeScript never land → `Cannot find module 'tailwindcss'`.
- With `NODE_ENV=development` forced, Next 15 build can fail on `/404` Html import — always clear NODE_ENV for `next build`.

### 6. Catalog + ship

- Update monorepo `README.md` structure tree + Current blanks table
- Gitignore already covers `_capture/`, `node_modules/`
- Commit + push `aegntic/aesthetic-blanks` `main`

Sparse-checkout note for consumers:

```bash
git sparse-checkout set <slug>
```

## PartText prompt craft

Every prompt should include:

1. Role of the field in the layout
2. **Original nuance** (rhetorical shape, not the original words)
3. **Chunk size** (words / lines)
4. **Tone**
5. **Avoid** (generics + “do not reuse source brand names”)
6. “Return only …”

`[USER_PROJECT]` is the rebrand target.

## Motion reverse-engineering

| Captured signal | Reconstruction |
|-----------------|----------------|
| Lenis / loco / smooth scroll | Optional soft wheel (`data-smooth="1"`) or document Lenis in AGENTS for brand pass |
| translateY mask wipe | `PartMotion type="mask"` |
| duplicated dual-line headlines (opacity 0 on enter) | `type="split"` (Wonder Makers class) |
| infinite horizontal strip | `type="marquee"` |
| staggered opacity/y | `type="stagger"` |
| mega section titles (~clamp 12–15rem) | `type="mega"` |
| section opacity 0 until in view | `type="gate"` / `fade` |
| light/dark theme chrome | class `dark` on `<html>` + theme toggle part |
| CSS keyframes names only | Encode intent in PARTS_MANIFEST notes + AGENTS Motion DNA |
| Swiper carousels | Static grids in blank; note Swiper swap in AGENTS for brand pass |
| WebGL decorative canvas | Optional; document in tokens, do not block ship |
| Framer site + Lenis + scroll-linked transforms | Scroll-scrubbed `useScroll`/`useTransform` parts (`chips`/`nodes`/`stack`) + sticky nav blur |
| Floating product status chips (scale+opacity) | `type="chips"` |
| Big metric cards y-translate | `type="metric"` |
| Workflow/tool node scale | `type="nodes"` |
| Ticket/card scale stack 0.7→1 | type="stack" |
| Hero full-bleed scale-down on scroll (~1.5→1) | type="scale" + useScroll/useTransform |
| Dual-line letter-split plate titles | type="split" (line wipe; note not per-glyph) |
| Full-screen menu ~96px labels | type="mega" |

Do not claim pixel-perfect GSAP/Framer timelines. Document approximation honesty in PARTS_MANIFEST `notes`.

## Multi-page agency pattern (proven: reformcollective)

When IA looks like Reform Collective:

- `/` featured work + manifesto + program CTA
- `/work` grid
- `/work/[slug]` case template (generic slugs, not client names)
- `/about` capabilities mega-type + marquee + testimonials
- `/nova` or program page if equity/accelerator exists
- `/contact` multi-step intake
- Full-screen menu overlay, not only top-link nav

## Multi-page product-studio pattern (proven: wondermakers)

When IA looks like Wonder Makers (senior product studio, services-heavy):

- `/` split dual-line hero + awards strip + featured work + what-we-build pillars + services teaser + edge + stats + FAQ
- `/work` dual hero + sector marquee + grid + awards mega + sister-division CTA
- `/services` deep pillars with tab bodies + numbered service blocks + process + engagement models + testimonials
- `/about` people hero + stats + mission + team grid + value posters + careers
- `/case-studies/[slug]` context + meta grid + concept + media + quote + outcome
- Light/dark toggle in nav; full-screen black collab footer with form
- Capture often yields 20–30 pages (many case studies) — scaffold ~12 generic case slots, not every client slug

See `references/product-studio-pattern.md`.

## Multi-page AI CX / Framer SaaS pattern (proven: lorikeetcx)

When IA looks like Lorikeet (AI support / concierge, Framer-built marketing site):

- `/` hero + floating status chips + proof + big metrics + anti-deflection compare + workflow nodes + resolved ticket stack + testimonials + CTA
- `/product` concierge omnichannel (Email/Chat/Voice/SMS/WhatsApp) + coach teaser
- `/product/coach` (or secondary agent) ops product: describe-to-configure, ask/build/test/ship
- `/pricing` outcome/credit plans (Start/Scale/Enterprise), not seat-only tables
- `/integrations` library grid by category (ticketing, telephony, knowledge, tools)
- `/customer-stories` + `/customer-stories/[slug]` filters + outcome stories (generic slots)
- `/about` mission + team; `/faq` accordion; `/get-a-demo` form + social proof
- Capture may hit 40+ pages (blog/glossary explosion) — blank only structural marketing routes; sample ~8 story slots
- Sticky/fixed product nav; Lenis on most pages; optional WebGL hero stage

See `references/ai-cx-framer-pattern.md`.

## Graphic portfolio / letter-matrix pattern (proven: akicreate)

When IA looks like Aki Create (Awwwards-nominee graphic designer portfolio):

- `/` letter-matrix hero · dual edge rails · center CTA · Featured/Works · **works slider of pairs** when `w-slider-dot` (dots + hairline arrows) · black invert talk footer
- `/about` same hero DNA + tinted band (pass-2 sky `#72a1c8`) · What I do + love columns + portrait · talk footer
- `/work/[slug]`: minimal nav · meta (type/role/year) · sections 01/02/03 with dual media on **tinted grounds** · next/prev pair
- Nav: `About | ※ | Works` (※ ~24px) · mint vertical nominee-badge *role*
- Stack often **Webflow + GSAP + ScrollTrigger + jQuery** — approximate with `fade`/`slide` + client slider
- Tokens (akicreate pass-2): paper `#fff` · secondary `#050505` · tertiary `#c3c3c3` · hot **Tobias ~43px / `#313131`** · body PP Neue Montreal 16/24 · gutter ~17px
- Capture often ~8 pages — generic `project-01`… slots only

See `references/graphic-portfolio-pattern.md`.

## Cinematic art-director pattern (proven: victorfuruya)

When IA looks like Victor Furuya (multidisciplinary designer / art director portfolio):

- `/` B&W hero bleed + black plate (role + dual-line title + year) · manifesto sticky previews · who/drives · full-bleed work slider · carve-into-memory triad · areas of focus mega list · core values · footer bleed
- `/works` mega title · work slider · index list
- `/about` carve hero · manifesto · bio + gallery · focus · values · footer
- Nav: name left · Works/About/Reach out opens **full-screen mega menu** (~96px Satoshi)
- Stack: Vite SPA + **Satoshi** + Lenis-class scroll; motion: `scale` | `split` | `mega` | stagger/fade
- **Image style prompts required** on every PartImage (`IMAGE_STYLE` bank)
- Capture often only 3 routes — still multi-page; do not ship home-only
- User "full animation nuance for every component" → motion DNA table in README/AGENTS

See `references/cinematic-art-director-pattern.md` and `references/image-style-prompts.md`.

## Studio showcase mode (blank DNA → collection product)

When user wants a site **showcasing the collection** (grids, multi-page live edit, export $$) **using** a blank's aesthetics:

1. Ship the blank first (capture → **pass-2 when nuances requested** → multi-page → build green → README).
2. Restyle `studio/` with that blank's layout DNA; catalog cards list **blanks**.
3. Advantages band is **interactive demos** (click → live contenteditable / part overlay / multipage deep-link / export gate / motion stack note / sparse-checkout cmd) — not static marketing cards alone.
4. If blank has a works slider, catalog uses the same dots/arrows chrome.
5. Live edit free (contenteditable + localStorage). Export gated (unlock; Stripe later).
6. `studio/` is a product folder, not a sparse-checkout blank.
7. Live preview: `rm -rf .next` + `env -u NODE_ENV npm run dev` after any production build (see pitfalls).

Proven: `akicreate` pass-2 DNA → `studio/` (Tobias-scale matrix, sky advantages with demos, blank slider, black LIVE EDIT footer, `/blank/[slug]`, `/pricing` :3410).

See `references/studio-showcase.md`.

## Exact-copy brand rebrand (layout A + copy B)

When the user wants blank aesthetics + another site's **exact** marketing copy (proven: lorikeetcx layout × apacai.ai → `/home/ae/AE/03_Vault/apacai-site`):

### Hard rules (user-enforced)

1. **Never rewrite, paraphrase, or "improve" brand copy.** Slight wording changes are failures.
2. Free edits only: layout placement, spacing, motion, tokens, nav structure, brand mark in chrome.
3. No string for a slot in capture → leave empty or reuse another **exact** string from the same brand. Never invent filler.

### Pipeline

1. Pick blank closest to aesthetic (`lorikeetcx` for Framer/Lenis chips-metrics-nodes-stack).
2. CloakBrowser capture brand site B → `_capture/copy_bank.json` (per-page blocks/bodyText/nav/h1).
3. Scaffold **outside** aesthetic-blanks (own folder/repo). `rsync` blank minus `node_modules`/`.next`.
4. `lib/copy.ts` — single locked bank of verbatim strings. Pages import only from here.
5. Remap routes to **brand IA**, not blank IA. Delete unused blank routes + dangling imports (`StoryCard`/`lib/content` will break typecheck).
6. Hardcode exact strings (prefer plain JSX over prompt-driven PartText for brand ships).
7. **Media harvest (do not stop at text-only).** CloakBrowser-download logos, wordmarks, headshots, partner marks, case art into `public/media/`; curate `lib/media.ts`; wire with `BrandImg` (static `src`), not blank `PartImage` drop-zones. User will flag missing logos/images if you skip this.
8. `npm install --include=dev` + `env -u NODE_ENV npm run build`.
9. AGENTS.md: copy-lock + aesthetic source + brand source + media path.

### Capture / parallel notes

- Video-led homes often sparse (tagline only). Re-slot About/partner paragraphs still present on the brand site — exact strings, not rewrites.
- Match quirks character-for-character (`57 %`, `130 + years`).
- After copy bank + nav/footer exist, write partner/about/case pages in parallel; workers must not invent strings.
- Media pass can run parallel to page JSX once harvest finishes; lock asset paths in `lib/media.ts` first.

See `references/exact-copy-rebrand.md` (includes media harvest + wire map).


## Pitfalls

- **CloakBrowser cannot authenticate into dashboards.** It captures PUBLIC
  sites only — no session, no credential, no logged-in state. Requests like
  "use CloakBrowser to log into Cloudflare/Porkbun/Stripe" are NOT possible.
  Use the provider's API or have the user act in their own browser. Never
  claim a browser login happened, and never invent credentials to "complete"
  the step. (Surfaced when a user asked to drive a logged-in Cloudflare session
  via CloakBrowser — it has no auth surface.)
- **next.config.ts without resolved typescript** → use `next.config.mjs` instead
- **`NODE_ENV=production` in the agent shell** → `npm install` skips devDependencies; always `npm install --include=dev` inside the blank
- **`NODE_ENV=development` during `next build`** → prerender dies with `<Html> should not be imported outside of pages/_document`; use `env -u NODE_ENV npm run build`
- **Parent lockfiles confuse Next workspace root** → set `outputFileTracingRoot` + webpack `@` alias to the blank directory
- **Missing `baseUrl` in tsconfig** → `@/` imports fail resolution
- **Monorepo lockfile noise** → blank stays independent; do not wire workspaces into aesthetic-blanks
- **Copying client names into prompts** → strip; use project-01 / story-01 slots
- **Shipping capture binaries** → keep screenshots under `_capture/` (gitignored)
- **WIE JSON-only path** (`packages/wie` in ditto) is NOT a parts blank — different product; aesthetic-blanks needs runnable Next app
- **Single-page stub for a multi-route site** when user asked full depth — expand routes to match IA
- **Legal/privacy/blog/glossary explosion** — omit from blank unless user asks; keep crawl for graph completeness only
- **`.md` or download URLs in crawl queue** → skip; Playwright reports `Download is starting`
- **Exact-copy rebrand: paraphrasing brand copy** → hard fail; all strings via `lib/copy.ts` from capture
- **Exact-copy rebrand: text-only ship** → user will call out missing logos/images; harvest + wire `public/media` before claiming done
- **Exact-copy rebrand: leave blank product routes** after remap → delete routes + dangling imports or typecheck dies
- **Leave PartImage upload zones as final brand UI** → wrong for rebrand; use static BrandImg/`/media` assets
- **Server page + `onSubmit` handler** → Client Component error; plain `action` form or `"use client"`
- **Shipping rebrand into aesthetic-blanks as a blank** → wrong; rebrand is a separate product project
- **Shipping `studio/` as a blank** → product catalog; label clearly, not sparse-checkout kit
- **Director dark scaffold left on light graphic portfolio** after rsync → rewrite globals/tokens/nav; Aki class is paper/ink
- **User said "add URL then USE it for the showcase"** → blank alone incomplete; restyle studio with that DNA same session
- **Pass-1 only after "second attempt / nuances"** → run pass-2 (`nuances.json`); lock Tobias size + about hex + slider from measured data
- **Oversized letter-matrix hot cells** (~8vw) when capture says Tobias `clamp(42px,43px,44px)` → trust measured `bigType`/`--tobias-size`
- **Static WorkPair stack when capture shows `w-slider-dot`** → implement 3-slide works slider (dots + prev/next)
- **`next dev` 500 `required-server-files.json` after `next build`** → shell `NODE_ENV=production` + stale prod `.next`; `rm -rf .next` + kill port + `env -u NODE_ENV npm run dev`
- **EADDRINUSE after killing npm parent only** → child `next-server` may keep the port; kill by port/PID then restart
- **Thin blank vs reform/wonder quality** → user will reject ("not even close"); every meaningful text needs full PartText prompts; full multipage IA; rsync quality kit first
- **Patching a rejected stub** → never; use scrap-and-rebuild protocol (wipe → rsync reform/wonder/lorikeet → rewrite IA)
- **Pass-2 nuances on a thin scaffold** → still a fail; nuances fix tokens/motion, not missing parts kit / prompt depth / routes
- **Presenting after one build green without visual compare to capture screenshots** → open home/about/case against `_capture` shots before claiming quality
- **PartImage placeholder = role only on cinematic/art-director blanks** → user asked style-of-image; use grade + composition + role (`references/image-style-prompts.md`)
- **"full animation nuance for every component" then one global fade** → ship per-zone motion table (hero scale, split, mega menu, slider, carve, focus)
- **Home-only for 3-route portfolio (Victor class)** → still multi-page: `/`, `/works`, `/about` minimum
- **Hardcoded source CDN hero/work images in blank mode** → PartImage drop zones + style prompts only

## Support files

- `references/capture-fields.md` — what the crawler must extract
- `references/blank-checklist.md` — pre-push acceptance checklist
- `references/product-studio-pattern.md` — Wonder Makers class IA + motion map
- `references/ai-cx-framer-pattern.md` — Lorikeet class IA + scroll-linked motion map
- `references/graphic-portfolio-pattern.md` — Aki Create class letter-matrix + pass-2 tokens + works slider
- `references/cinematic-art-director-pattern.md` — Victor Furuya class Satoshi/Lenis/plate/scale/split + IMAGE_STYLE
- `references/image-style-prompts.md` — style+role prompts on every PartImage
- `references/quality-bar-and-scrap.md` — thin-stub reject signals + scrap-and-rebuild protocol (reform depth)
- `references/studio-showcase.md` — collection catalog + interactive advantages + live edit free + export $$
- `references/exact-copy-rebrand.md` — layout A + verbatim copy B + media harvest/wire map

- `scripts/capture_site.py` — CloakBrowser full-depth crawler (`python3 capture_site.py URL slug max_pages`)
- `scripts/deep_nuance.py` — pass-2 token/font/lib/slider/scroll probe → `nuances.json`

## Done definition

**Blank mode**

- [ ] Capture artifacts exist locally (gitignored); pass-2 when nuances requested
- [ ] Blank meets **quality bar** (reform/wonder depth — see Hard constraints)
- [ ] Blank builds (`npm install --include=dev && env -u NODE_ENV npm run build`)
- [ ] PARTS_MANIFEST + AGENTS.md + design tokens + prompts/README present
- [ ] Visual check vs `_capture` screenshots (home + key interior)
- [ ] Root README lists the blank
- [ ] Pushed to `aegntic/aesthetic-blanks`

**Studio showcase mode** (when in scope)

- [ ] Source blank shipped first
- [ ] `studio/` uses that blank's DNA; new blank listed
- [ ] Live edit free; export gated
- [ ] Studio build green

**Exact-copy rebrand mode**

- [ ] Brand site captured with `copy_bank.json`
- [ ] `lib/copy.ts` holds only verbatim brand strings
- [ ] Routes match brand IA; dead blank routes removed
- [ ] Logos + key images harvested to `public/media/` and wired (`lib/media.ts` / BrandImg)
- [ ] Build green; AGENTS.md states copy-lock + dual sources + media
