# Visual QA — layout probe (aegntic.ai)

Use when the user wants concrete layout bugs with CSS selectors, chrome parity, or “fix spacing/overlaps” on home vs generator pages.

## Preview

```bash
cd /home/ae/AE/aegnticdotai
# if not already serving dist or public:
npx --yes serve -l 4173 dist   # or public after build:pages
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:4173/
```

## Playwright multi-viewport (preferred)

Viewports: **390×844**, **768×1024**, **1440×900**.  
Pages: `/`, `/projects/`, `/blog/`, `/about/` (add `/audits/` if chrome changes).

Per page measure:

1. **Chrome**
   - `!!document.querySelector('.nav-menu-btn')`
   - `.nav-links` → `getComputedStyle(...).display` (must not be sole nav on mobile)
   - Footer children classes + height + padding (home vs subpage must match after unify)
2. **Overflow**
   - `documentElement.scrollWidth > clientWidth`
   - elements with `getBoundingClientRect().right > clientWidth + 2`
3. **Overlaps** (AABB)
   - `.hero-headline` vs `.hero-render img`
   - `.cta-display` vs `.cta-figure img`
   - `.hero-scroll` vs `.hero-headline` (mobile)
4. **Section padding audit**
   - `.intro`, `.ae-promo`, `.work`, `.services`, `.cta`, `.prefooter-strip`, `.footer`, `.page`
5. **GSAP resting state**
   - Wait for real `body.gsap-ready` + scroll section into view
   - Dump `.section-heading .split-inner` transforms — non-zero `translateY` + `overflow:hidden` mask = clipped title bug
6. **Services**
   - card count vs CSS nth-child rules; `position` absolute vs sticky; title font-size vs card height

Screenshot viewport + key mid-page scrolls (`intro`, `work`, `services`, `cta`, `footer`). Store under `/tmp/aegntic-qa/` for the session.

## Report shape (user-facing)

1. Ranked table: **severity | bug | file | selector | fix direction**
2. **Unified chrome spec** (nav + footer — one system)
3. **Spacing scale** (rem tokens; hard max section Y)
4. **Delete vs fix** lists

Do not ship unsolicited CSS in a QA-only ask.

## Spacing scale (target after fix)

| Token | rem | Use |
|-------|-----|-----|
| space-3 | 1.5 | card gap mobile |
| space-4 | 2 | card gap desktop / footer gap |
| space-5 | 3 | label→heading breathing |
| space-6 | 4 | section pad mobile Y |
| space-7 | 6 | section pad tablet Y |
| space-8 | 8 | section pad desktop Y **max** |
| content-max | 1200px | `.page` |
| wide-max | 1400px | work/intro/prefooter |

No section padding-Y above `--space-8`. Adjacent full-pad sections: reduce one side.

## Dual-chrome acceptance criteria

- [ ] Every page has `.nav-menu-btn` + working `#site-menu` at 390px
- [ ] No page relies on `.nav-links` alone
- [ ] Footer structure identical (marquee optional sitewide or nowhere)
- [ ] Home logo `href="/"` (not `#`)
- [ ] Subpage mobile is not logo-only
- [ ] Shot proves dark MENU (`#0c1016`) + fully legible hero H1 without interaction
- [ ] Unique work card images (no shared aedex/cldcde src)
- [ ] `.latest-offer` not nested inside `.work-item-sub`

## Headless limits

- `google-chrome --screenshot` = **viewport only** (not full document)
- Hash `#section` often does not scroll; use dump-dom text or CDP `scrollIntoView`
- Blank mint + centered “ae” → loader/GSAP first, not missing copy
- Prefer `npx vite preview` on **built dist** after `npm run build`

## Delete candidates (layout debt)

- Subpage-only `.nav-links` / `.nav-cta` if home menu is canonical
- GSAP `data-split` on short `.section-heading`s
- Services absolute tops for 5 cards when DOM has 3; stale `min-height: calc(5 * 6rem + …)`
- `img.work-bg-contained` + `.work-item:first-child` dark bg (AE Audits leftover)
- Duplicate work label+heading pair; duplicate aedex/cldcde image src

## Sources of truth

- Home chrome/CSS: root `index.html` (inline `<style>` + menu markup)
- Subpage chrome: `scripts/build-site.mjs` → `shell()` + `public/site.css`
- After unify: prefer shared chrome CSS consumed by both; generator emits same nav/footer HTML as home
