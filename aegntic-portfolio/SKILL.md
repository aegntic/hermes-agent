---
name: aegntic-portfolio
description: "aegntic.ai portfolio — bot-readable routes, aedex+Cognitive OS product-first home, anti-dilution IA, surgical craft edits, CF Pages"
category: design
version: 0.8.0
---

# aegntic.ai portfolio

Maintain https://aegntic.ai as a bot-readable Cloudflare Pages site. Repo: `/home/ae/AE/aegnticdotai` (GitHub `aegntic/aegnticdotai`). CF project: `aegntic-ai` (domains aegntic.ai, www).

## Product focus (2026-07 — do not regress without ask)

1. **Twin products on the home spine:** **aedex** (https://aedex.ing) + **Cognitive OS** (`/cognitive-os/`). Home is product infrastructure, not a hire/about page with ego stats.
2. **aedex** = primary commercial product (promo + work #1 + electric moments). **Cognitive OS** = flagship craft system (own home section + menu + work #2). Never demote Cos to a buried-only artifact.
3. **AE Audits = selective**, not top offer. Keep `/audits/` + footer; never re-elevate to sole homepage “Latest” without ask.
4. **Person brand teal** on aegntic.ai: `--accent: #00b39f`. **Product electric blue** for aedex moments: `#1fb6ff` (promo override only; don’t repaint whole site blue).
5. **Sibling monorepo:** real aedex/ae-cli code = `/home/ae/AE/03_Vault/ae-cli` (package name `aedex`). `/home/ae/AE/01_Laboratory/aedex` is an empty husk — ignore.
6. **Risky IA / full redesigns:** ship on a **feature branch** until user explicitly approves merge. Do not merge to `main` “to finish.”

### Home narrative (product-first, not about-page)

User correction: home read as “about without ego” — too wordy, no clear value/product. Cos craft was “lost in the fray.”

| Section | Job |
|---------|-----|
| Hero | Product line (e.g. “Products for production agents.”) — not bio |
| Purpose | Two product lines only. Stop after aedex + Cos. |
| aedex promo | Dark band, electric accent, CTA aedex.ing |
| Cognitive OS | Own band; `/cognitive-os/`; keep standalone page craft |
| Work | “Shipped products.” aedex → Cos → craft proof |
| Engage | aedex / Cos / custom hire — hire third |
| CTA | Short (“Need it built?”). `.cta-copy` clear of arm art |

Big **full** section titles. See `references/product-first-home.md`.

### Copy anti-noise (user: “this is all extra noise”)

Do **not** add filler that restates nav or work grid:

- No “Everything else (CLDCDE, Prologue, …) is the same craft…”
- No fake purpose stats (`aedex/Primary product`, `Cos/Agent OS`, `Open/Public proof`)
- No triple-say product names (purpose + promo + stats + work labels)
- Purpose = two short product sentences max; cut on request without defending

## Anti-dilution IA (nav ≤7)

Canonical nav: **Home · Work · Notes · aedex · Cognitive OS · Operator · Compound Engineering · FPEF · ae-cli · Privacy · About** (+ Contact CTA).

| Route | Role |
|-------|------|
| `/` | Product spine: aedex + Cos + curated work + hire tertiary |
| `/projects/` | ≤7 keepers from `content/projects.json` |
| `/blog/` (label Notes) | **Single** writing index |
| `/about/` | Short bio + proof links |
| `/audits/` | Demoted selective offer |
| `/cognitive-os/` | **Flagship product page** — home section + menu + work card. Preserve standalone Cos craft; never drop when culling IA |
| `/cognitive-operator/` | **Operator thesis** (sovereign runtime narrative) — distinct from Cos. `public/cognitive-operator/index.html`. MENU/fonts/footer parity; sitemap + projects card; Related → Cos + aedex |
| `/compound-engineering/` | **Methodology page** — compound engineering principles, references to blog posts + project implementations. Uses `.section-heading-back` + `.section-heading-front` glass/platinum 3D treatment |
| `/fpef/` | **Framework page** — Find-Prove-Evidence-Fix debugging framework, links to blog writeup + project. Uses glass/platinum 3D heading treatment |
| `/ae-cli/` | **Tool page** — ae-cli CLI, npm/GitHub links. Uses glass/platinum 3D heading treatment |
| `/privacy/` | **Privacy Policy** — minimal data collection, Cloudflare D1, no cookies/tracking. Generator shell with unified chrome |
| `/research/` | **Not a second index** — 301/stub → `/blog/` |

Rules:
- One URL per idea. Never dual Research+Blog indexes of the same corpus.
- Projects need a **non-org-root** URL + one falsifiable claim. No `github.com/aegntic` dump cards.
- Home work ⊆ public projects. One "Latest" badge sitewide.
- `public/sitemap.xml` is the only sitemap. Neutralize fantasy `SITEMAP.md` (never rebuild from it).
- Unknown paths **404** — no SPA `/* → index.html 200`.

Blog public set = allowlist file `content/blog-public.txt` (one slug/line). Unlisted posts may keep URLs + `noindex`; generator indexes allowlist only. Target ~12–18 public notes.
- Unknown paths **404** — no SPA `/* → index.html 200`.

Blog public set = allowlist file `content/blog-public.txt` (one slug/line). Unlisted posts may keep URLs + `noindex`; generator indexes allowlist only. Target ~12–18 public notes.

## Architecture (do not regress)

1. **Home** = root `index.html` (hand-authored light-theme portfolio; GSAP cosmetics only — content is server HTML).
2. **Subroutes** = static HTML under `public/{blog,projects,audits,about}/…/index.html` (+ research redirect stub) via `scripts/build-site.mjs`.
3. **Blog source** = `public/content/blog/*.md` + allowlist `content/blog-public.txt`.
4. **Projects source** = `content/projects.json` (`featured`/`home` flags optional; keep list short).
5. **Build** = `node scripts/build-site.mjs && vite build` → `dist/`.
6. **Shared chrome (intent)** = one nav+footer for home and generator. Today home chrome is inline in `index.html`; subpages use `public/site.css` + `build-site.mjs` `shell()` — keep them in lockstep until fully extracted. Not React.

Vite copies `public/` → `dist/`. Nested pages use **root-absolute** paths (`/ae-logo.webp`, `/site.css`).

## Bot readability (non-negotiable)

"Works and readable by bots" means all of:

1. Real HTML at each URL (not JS-injected main content).
2. `public/robots.txt` → Allow + Sitemap.
3. `public/sitemap.xml` — **only URLs that exist**. No phantom routes from SITEMAP.md dreams.
4. `public/llms.txt` — agent-facing summary (services, projects, post list, contact).
5. **Never** SPA catch-all: `/*  /index.html  200` makes every path return the homepage title to crawlers. That was the production gap.

`_redirects` lives in **`public/_redirects`** (must ship inside `dist/`). Keep only explicit 301s; no wildcard HTML fallback.

## Content / IA change workflow

1. Inventory sources + live curl titles (not session memory alone).
2. Edit `content/projects.json` and/or `content/blog-public.txt` first — fewest-files source of truth.
3. `npm run build:pages` (local `pandoc`). Commit generated `public/**` so CF without pandoc still ships.
4. Home menu/footer/work: Work=`/projects/`, Notes=`/blog/`, aedex external, Compound Engineering, FPEF, ae-cli, Privacy, About; **do not** re-add Research peer or dual Blog+Research CTAs.
5. Generator rebuilds sitemap + llms from **keep sets only** (not full 60-post dump).
6. Full IA refactors → branch `feat/…`, push branch, **wait for approve** before merge to main.
7. Live verify: distinct `<title>` per route; research redirects to notes; aedex is primary promo. SPA regression = every path shares home title.

## Deploy

1. Default: push **branch** for review; merge/main only on explicit approve when IA is in flux.
2. CF Git on `aegntic-ai` deploys from connected branch/main — know which before pushing.
3. `wrangler pages deploy dist --project-name=aegntic-ai` only with valid token; OAuth expires.
4. Rebase if remote advanced `index.html`: keep **remote visual design**, re-apply route/offer links only.

## Contact form (Work with me)

Home CTA + floating button expand `#contactFormPanel` under `#contact` (not mailto-primary).

1. Fields: name, email (required), subject, message (required) + honeypot `company`
2. `POST /api/contact` → `functions/api/contact.ts` → D1 `messages`
3. API failure → status offers `mailto:hello@aegntic.com`
4. Menu `href="#contact"` opens panel after scroll

Do not strip the form back to mailto-only unless asked. No Resend/email fanout unless asked.

## Visual edit gate (still absolute)

**Zero visual edits** (theme/surface/hero/CTA/nav/logo) until reference screenshot yields exact hex + light/dark section map.

1. Reference PNG
2. Vision pass → hex table per section
3. Only then touch CSS vars / surfaces

Brand-hex notes live in session artifacts if needed; layout QA is separate (below + `references/visual-qa-layout.md`).

## Surgical edit rule (user hard correction)

**“Some parts fixed — you also fucked with lots of parts that were not broken.”**

When fixing subpage chrome, IA, or one collision:

1. **Restore known-good craft first** (`git checkout main -- index.html` or last good commit) if the homepage was working visually.
2. Re-apply **only** the intentional delta (menu labels, aedex promo, Cos section, allowlist). Diff should be content/IA, not a GSAP rewrite.
3. **Never** “quality pass” by gutting: services sticky stack, intro bleed, `data-split` animations, loader choreography, section padding rhythm — unless that specific element is the reported bug.
4. Prefer `git show main:index.html` + surgical string replace over multi-k rewrite of CSS/JS.
5. Subpage `site.css` / `shell()` may unify chrome **without** linking conflicting global CSS into home if home already owns its system.

Details: `references/surgical-edit-do-not-regress-craft.md`

## Dual chrome (known failure class — fix root, not one page)

Home (`index.html`) and generator shell (`scripts/build-site.mjs` + `public/site.css`) must stay lockstep. User flags menu/font mismatch across pages immediately.

### Canonical MENU pill (home-exact)

1. **Order:** `.nav-menu-btn-text` (Menu/Close) **then** `.nav-menu-btn-icon` (two dots). Never icon-first.
2. **CSS:** match home sizes/easings — not a “close enough” subpage restyle.
3. **Open state:** `.menu-close` → `transform:translateY(0)` only (never `translate(-50%,0)`).
4. **Fonts (user ban on Space Grotesk):** body = **Inter** 400–700. Display = **Satoshi** (Fontshare `api.fontshare.com`) → Helvetica Neue → Helvetica → Arial. Never reintroduce Space Grotesk on Cos hero, Operator thesis, or home display hooks.
5. **Standalone product pages** (`/cognitive-os/`, `/cognitive-operator/`): same MENU + `#site-menu`, **not** `.nav-back`. Both were orphan SOHub pages.
6. **Items:** Home · Work · Notes · aedex · Cognitive OS · Operator · About · Contact.
7. After shell/`site.css` edits: regenerate and spot-check button order + Satoshi load on `/`, `/blog/`, `/projects/`, `/cognitive-os/`, `/cognitive-operator/`.

**Rule:** one nav + one footer. Never a third nav pattern. Details: `references/chrome-parity-menu-fonts.md`.

## Visual QA workflow (layout, not brand hex)

User quality bar (2026-07): IA-only shipping without real screenshots was rejected as “bottom of the barrel.” **Never claim the branch is ready until shots show: dark MENU pill, visible hero H1, and subpage nav matching home.**

1. Confirm preview (`curl` 200) on **built dist**.
2. Multi-viewport (390 / 768 / 1440): `/` + `/projects/` + `/blog/` + `/about/`.
3. **Chrome `--screenshot` = viewport only** (not full page). Hash `#section` often does **not** scroll in headless. Verify below-fold via dump-dom text, CDP/Playwright `scrollIntoView` + shot, or real scroll JS.
4. **Blank home first:** if shot is only centered “ae” / empty mint, do **not** rewrite copy — check loader + GSAP traps below.
5. Measure menu contrast (`#0c1016` pill on `#f0f6f8`), footer parity, overlaps, padding stacks.
6. Report: ranked **severity → file → selector → fix**. Fix chrome/GSAP/loader root, not one-off card padding.

Recheck: hero H1 without interaction; services not absolute pile; work cards not clip-hidden; one nav pattern; aedex electric `#1fb6ff` only in promo.

### P1 layout collisions (ship checklist)

- [ ] Hero H1 ∩ robot @1440: no heavy overlap (headline ~14–16ch; render `min(40vw,460px)`)
- [ ] CTA display ∩ arm: wrap copy in `.cta-copy{max-width:min(36rem,52%)}`; arm ~`min(42vw,520px)` right-bleed; short headline; section `overflow:hidden`. Do not run 9–10rem type through the figure.
- [ ] Intro pad on spacing scale (hook mb ~2–3rem, not 7rem empty band)
- [ ] One work heading — not “SELECTED WORK” + “Selected work.”
- [ ] Unique work thumbs — never share src across aedex + CLDCDE
- [ ] `.latest-offer` sibling of title, not nested in `.work-item-sub`
- [ ] Home logo href="/" not "#"
- [ ] Projects grid auto-fill minmax(280px,1fr)
- [ ] Work with me → `#contactFormPanel` POST /api/contact (not mailto-primary)

Active branch pattern: `feat/anti-dilution-aedex-focus` until explicit merge approve.

## GSAP / loader visibility traps (critical)

Produced blank homepage while DOM still had copy. Prefer **delete the trap**.

| Trap | Symptom | Fix |
|------|---------|-----|
| `.page-loader` + `window.load` | Splash forever if CDN stalls | Prefer **no loader**; else hard ceiling ≤1.2s |
| `data-split` + `yPercent:120` | Hero H1 “missing” | No split on critical titles |
| `body.gsap-ready .reveal-fade{opacity:0}` | Sections stay invisible | Hide only under `.gsap-armed`; default visible |
| ScrollTrigger `… reverse` + opacity 0 | Scroll-back re-hides | `play none none none` or no opacity-0 content anims |
| Work `clipPath` + leaveBack | Cards clipped/gone | Kill clip reveals or force `clip-path:none` |
| Services `position:absolute` stack | Overlapping titles | Relative vertical stack unless scrub proven |

Cosmetic motion optional. **Readable static HTML is not.** GSAP loses to content.

Details: `references/gsap-loader-visibility-traps.md`

## Pitfalls

- Over-fixing unbroken home craft while fixing subpages/IA — restore main craft, re-apply only intentional delta (`references/surgical-edit-do-not-regress-craft.md`).
- Treating home as about/hire page — product spine is aedex + Cognitive OS (`references/product-first-home.md`).
- Dropping Cognitive OS from home/menu during “anti-dilution” cleanup.
- Putting `_redirects` only at repo root — Vite won't copy it into `dist/` unless it is under `public/`.
- Adding sitemap URLs for fantasy routes that do not exist yet.
- Linking work cards to external URLs only — bots need on-domain project pages; external live URLs go on the project detail CTA.
- New npm markdown deps — use system `pandoc` in the generator.
- Assuming `/audits` and `/audits/` are the same if an older `audits.html` still exists; prefer `/audits/` directory index from the generator.
- Committing SPA catch-all "for client routing" on a mostly-static content site.
- **CF `.html` ↔ bare-path redirect loop**: our `/foo → /foo.html` 301 fighting CF `/foo.html → /foo` 308. curl -L oscillates forever. Fix: `public/<name>/index.html` → live `/name/`; 301 old `.html` to `/name/`. Cognitive OS is `/cognitive-os/` — never restore `/cognitive-os  /cognitive-os.html  301`.
- **Dual chrome**: editing only `index.html` nav/footer leaves subpages broken (and vice versa). Mobile subpage nav death = `.nav-links{display:none}` without home’s `.nav-menu-btn`.
- Icon-before-label menu or Space Grotesk / mismatched display font — “inconsistent menu / fonts don’t match”. Display = Satoshi/Helvetica only (`references/chrome-parity-menu-fonts.md`).
- Purpose noise: filler portfolio list + aedex/Cos/Open stat tiles — delete on sight (user: “this is all extra noise”).
- Orphan product URLs with nav-back + old fonts while home has MENU — when “fixing” a path, integrate chrome + sitemap + nav + Related products.
- Generator requiring `projects.json` `body` — use `(p.body || p.summary || '')`; optional fields must not crash `build-site.mjs`.
- Treating GSAP split glitches as missing copy — check **loader + `.split-inner` transform** before rewriting content.
- Shipping “IA complete” without a shot that shows **hero H1 + dark menu** — user will reject.
- Headless `--screenshot` alone as full-page proof — viewport-only; dump-dom text or real scroll first.
- Visual QA from stale session screenshots — rebuild dist, restart preview, re-shot.
- Accidental `git add` of root media dumps / `preview-shots/` while committing content.
- **Duplicate navs in source pages** (privacy, cognitive-os, cognitive-operator) — when cleaning up source HTML in `public/`, remove all but the body content; generator `shell()` adds unified chrome. Keep: meta tags, JSON-LD, unique body sections. Drop: duplicated `<nav>`, `<footer>`, inline `<script>`, duplicate `<style>`.

## Commands

```bash
cd /home/ae/AE/aegnticdotai
npm run build:pages    # regenerate public routes
npm run build          # pages + vite → dist/
# verify titles / no redirect loop
curl -sL --max-redirs 3 https://aegntic.ai/blog/ | grep -o '<title>[^<]*'
curl -sL --max-redirs 3 https://aegntic.ai/cognitive-os/ | grep -o '<title>[^<]*'
```

## Support files

- `references/visual-qa-layout.md` — Playwright probe, dual-chrome checklist, spacing scale, ranked-bug report shape
- `references/static-routes-bot-readability.md` — route map, SPA anti-pattern, CF redirect loops, contact API
- `references/anti-dilution-aedex-focus.md` — aedex-first IA, allowlist, branch name, keep lists, accents
- `references/gsap-loader-visibility-traps.md` — blank-home diagnosis, split/clip/loader kill list, headless limits
- `references/session-2026-07-quality-bar.md` — “bottom of barrel” rejection → fix order + quality bar
- `references/surgical-edit-do-not-regress-craft.md` — restore main craft; only re-apply intentional IA/product delta
- `references/product-first-home.md` — aedex + Cos twin products; section jobs; anti-about-page; anti-noise
- `references/chrome-parity-menu-fonts.md` — MENU label-then-dots; Inter body + Satoshi/Helvetica display (no Space Grotesk); Cos/Operator no nav-back
- `references/cognitive-operator-integration.md` — thesis page path, chrome parity, Related Cos/aedex, sitemap/projects
- `references/generator-shell-pattern.md` — shell() function, menu items, build functions, section heading treatment (glass/platinum 3D), cleanup rule for public/ source files, build order, dual chrome fix
