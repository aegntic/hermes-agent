---
name: reference-site-rebuild
description: Rebuild a live SaaS/reference site as a working app (not a mock) plus SEO comparison hub. Probe design/product, implement core feature end-to-end, own-brand vs original, fair competitor pages.
---

# Reference site rebuild

Use when the user pastes a live product URL and asks to probe it, rebuild it for real, and/or add `/compare` SEO pages against competitors and the original brand.

## Phase 1 — Probe before code

1. **Product truth:** core promise, who it’s for, the **one core action** (what people come to do).
2. **Surface map:** pages, nav, auth, dashboard, pricing, legal, API/docs domains.
3. **Visual system:** theme (e.g. DaisyUI emerald), palette, type, spacing, card/button energy. Prefer live page; if bot-walled, Wayback `id_` + CSS/font clues.
4. **Data/state:** accounts, uploads, schedules, results, history.
5. **API truth > marketing.** Marketing and competitor compare pages lie. Prefer OpenAPI, CLI skills, GitHub.

### Probe tricks

- **Scalar/Nest docs:** OpenAPI often embedded in HTML (`data-configuration` or `#api-reference`). Parse JSON; don’t wait for `/openapi.json`.
- **Vercel 429 / bot wall:** don’t loop curl. Use Wayback CDX + `id_` snapshots, GitHub, npm, API host, or real browser.
- **Wayback:** gunzip if body starts with `1f 8b`; strip scripts for readable copy.
- **Competitor research:** 5–8 real same-category products people search (“X alternative”, “X vs Y”).

## Phase 2 — Rebuild for real

### Brand

- Give the rebuild **its own name** so you can ship `/compare/{original-brand}` fairly.
- Match look/energy of the reference; improve clunk without losing identity.

### Core feature must work

- End-to-end path: input → process → persisted result → UI verdict.
- If the real product needs OAuth you don’t have: build **local adapters** that enforce the same rules (limits, required media, caption transforms) and return per-target results — not a hardcoded always-success mock.
- Mark `// ponytail: …` where adapters swap for live APIs later.
- AI only if it’s part of the core (or a clear assist): wire real model keys when present, deterministic fallback when not — never a single canned string.

### Whole flow

- Landing, auth, place where the core feature lives, seeded data so no empty desk.
- File/JSON/SQLite store is enough for lab demos; cookie sessions fine.
- Responsive, hover/loading/empty states.

### Minimal stack default

Next.js App Router + Tailwind + route handlers + `data/db.json` (or equivalent). No new deps until needed.

## Phase 3 — SEO comparison set

Same design system as the app.

| Route | Purpose |
|-------|---------|
| `/compare` | Hub: blurb + link per competitor |
| `/compare/[slug]` | One page per competitor |
| Include original brand | e.g. `/compare/post-bridge` |

### Every compare page needs

- Title/H1: `{App} vs {Competitor}: features, pricing and which is better in {year}`
- Unique meta description + Open Graph
- Side-by-side table (features, pricing, free tier, platforms/API, ease)
- Honest intro + verdict (favor this app where true; **no invented weaknesses**)
- FAQ aimed at real queries (“Is X a Y alternative?”, “X vs Y which is better?”)
- JSON-LD: `FAQPage`, `BreadcrumbList`, `Product` (and hub `CollectionPage` if useful)
- CTA → signup/core feature
- Internal links: landing ↔ hub ↔ sibling compares
- Sitewide: semantic HTML, `sitemap.xml`, `robots.txt`, clean slugs

### Fairness rule

Do not copy a competitor’s biased compare matrix blindly. Verify against their docs/API.

## Pitfalls

- Treating marketing feature checkmarks as API truth
- Cloning the original **name** then being unable to rank “vs original”
- “Working” UI that always returns success with no validation
- Skipping seed/demo credentials on the landing page
- Blocking the whole build on live third-party OAuth
- Empty compare pages with no structured data
- **Stale dev/prod server on the port**: after adding routes or a bulk rename, an old `next start`/`bun run start` PID still holding the port serves 404s for new routes until killed. Kill by PID (or `fuser -k <port>/tcp`), don't just re-run build — build succeeds while the dead server answers. Verify new routes return 200 before declaring done.

## Checklist before handoff

- [ ] Core action works without the original vendor account
- [ ] Demo login printed on landing
- [ ] Build passes; smoke: home, compare, auth, one core POST
- [ ] Sitemap lists compare URLs
- [ ] One runnable check for non-trivial transform logic (e.g. caption link strip)

## Related

- Social schedulers: `postiz` / `postiz-self-host` (CLI + Docker). Post Bridge competitor detail: [references/post-bridge.md](references/post-bridge.md)
- Lab example: **Social Skills** (rebrand of Postlane) `/home/ae/AE/01_Laboratory/postiz/social-skills` · port 3456 · `demo@socialskills.app` / `demo1234`. Full recipe: [references/social-skills-recipe.md](references/social-skills-recipe.md)
- **Memory viz add-on**: gbrain `/journey` page governed by Cognitive OS v3 (scope/forgetting-curve/redaction) — see `gbrain-journey` skill.
