# Generator Shell Pattern — Section Heading Treatment (2026-07)

All generated pages use the unified `shell()` function from `scripts/build-site.mjs`. The chrome (nav, menu, footer) is injected by the shell; page bodies must only provide the unique main content.

## shell() function

Single source of truth for chrome on all generated pages.

```js
function shell({ title, description, canonical, body, active = '', jsonLd = null, electricCta = false }) {
  // Returns full HTML with:
  // - <head> with fonts (Inter + Satoshi via Fontshare)
  // - <nav> with .nav-logo + .nav-menu-btn (label-then-dots)
  // - #site-menu dropdown with canonical items
  // - <footer> with marquee + links
  // - toggle/closeMenu scripts
}
```

## Menu items (canonical order)

```js
const items = [
  ['/', 'Home', 'home'],
  ['/projects/', 'Work', 'projects'],
  ['/blog/', 'Notes', 'blog'],
  ['https://aedex.ing', 'aedex', 'aedex'],
  ['/cognitive-os/', 'Cognitive OS', 'cognitive-os'],
  ['/cognitive-operator/', 'Operator', 'cognitive-operator'],
  ['/compound-engineering/', 'Compound Engineering', 'compound-engineering'],
  ['/fpef/', 'FPEF', 'fpef'],
  ['/ae-cli/', 'ae-cli', 'ae-cli'],
  ['/privacy/', 'Privacy', 'privacy'],
  ['/about/', 'About', 'about'],
  ['/#contact', 'Contact', 'contact'],
];
```

## Build functions for new routes (2026-07)

```js
function buildPrivacy() {
  // Extracts body from public/privacy/index.html
  // Wraps with shell({ active: 'privacy' })
}

function buildCompoundEngineering() {
  // Inline body content
  // Wraps with shell({ active: 'compound-engineering' })
}

function buildFPEF() {
  // Inline body content
  // Wraps with shell({ active: 'fpef' })
}

function buildAeCli() {
  // Inline body content
  // Wraps with shell({ active: 'ae-cli' })
}

function buildCognitiveOS() {
  // Full OS spec with 3 major sections (System, Ten Layers, Memory Stack, Verification Chain)
  // Wraps with shell({ active: 'cognitive-os' })
}

function buildCognitiveOperator() {
  // Thesis with 3 sections (Thesis, Four Primitives, Principles, Open Work)
  // Wraps with shell({ active: 'cognitive-operator' })
}
```

## Cleanup rule for public/ source files

When adding a generator function, clean the source file in `public/<route>/index.html` to **only**:
- Meta tags (title, description, canonical, OG, Twitter)
- JSON-LD script (if any)
- Unique body content (sections, articles, main)
- Route-specific inline styles/scripts

**Delete from source:**
- All `<nav>`, `<footer>`, `<header>` chrome
- Duplicate `<style>` blocks (use /site.css + shell)
- Duplicate `<script>` toggle/closeMenu (shell provides)
- Old `.nav-back` button + old menu markup
- Scroll progress bar, floating CTA, GSAP init (shell handles or page handles own)

This avoids duplicate navs in output (seen on privacy, cognitive-os, cognitive-operator).

## Section Heading Treatment

Every section on generated pages follows this markup structure:

```html
<div class="section-header">
  <div class="section-label">Label</div>
  <div class="section-heading-wrap">
    <div class="section-heading-back">lowercase back</div>
    <div class="section-heading-front">Proper Case Front</div>
  </div>
  <p class="section-desc">Description text</p>
</div>
```

### CSS Classes (in `public/site.css`)

| Class | Purpose |
|-------|---------|
| `.section-header` | Container, `position:relative`, `margin-bottom:3rem` |
| `.section-label` | Uppercase eyebrow, muted color, line before |
| `.section-heading-wrap` | `display:inline-flex; flex-direction:column; gap:0.25rem; position:relative` |
| `.section-heading-back` | Big lowercase, `opacity:0.15`, `z-index:0`, `user-select:none`, `pointer-events:none` |
| `.section-heading-front` | Glass/platinum gradient text, text-shadow stack, drop-shadow filter, `z-index:1` |
| `.section-heading-front em` | Accent color gradient override |
| `.section-desc` | Description below, max-width constrained |

### Key Properties

```css
.section-heading-back {
  font-size: clamp(3.5rem, 8vw, 7rem);
  text-transform: lowercase;
  opacity: 0.15;
  z-index: 0;
}
.section-heading-front {
  font-size: clamp(2.35rem, 5.5vw, 3.75rem);
  background: linear-gradient(135deg, #ffffff 0%, #e8eef0 30%, #d9e0e3 60%, #ffffff 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: 
    0 1px 0 rgba(255,255,255,0.8),
    0 2px 4px rgba(0,0,0,0.08),
    0 4px 8px rgba(0,0,0,0.05),
    0 0 0 1px rgba(255,255,255,0.3),
    0 0 20px rgba(255,255,255,0.2);
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.06)) drop-shadow(0 8px 16px rgba(0,0,0,0.04));
  z-index: 1;
}
.section-heading-front em {
  background: linear-gradient(135deg, var(--accent) 0%, #00d4aa 50%, var(--accent) 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}
```

## Build Functions Pattern

Each generated page has a `buildX()` function in `scripts/build-site.mjs` that calls `shell({ body: \`<main class="page">...</main>\` })`.

The body template uses:
- `<main class="page">` — page container with proper padding
- `<div class="section-header">...</div>` — per section
- `<article class="prose">` — body content (markdown-rendered or hand-written)
- Section headers for both top-level and in-article subsections

## Pages Using This Pattern

| Route | Build Function | Notes |
|-------|---------------|-------|
| `/cognitive-os/` | `buildCognitiveOS()` | Full OS spec with 4 major sections |
| `/cognitive-operator/` | `buildCognitiveOperator()` | Thesis with 4 sections |
| `/compound-engineering/` | `buildCompoundEngineering()` | Methodology with 3 sections |
| `/fpef/` | `buildFPEF()` | Framework with 3 sections |
| `/ae-cli/` | `buildAeCli()` | Tool page with 2 sections |
| `/privacy/` | `buildPrivacy()` | Reads existing `public/privacy/index.html` body, wraps in shell |

## Dual Chrome Fix

Previously, `public/cognitive-os/index.html`, `public/cognitive-operator/index.html`, and `public/privacy/index.html` had duplicated nav/menus/scripts. Now they are clean source files (or extracted at build time) and the generator `shell()` injects the single canonical chrome.

**Rule:** Source files under `public/` must contain ONLY the unique body content. No `<nav>`, no `<footer>`, no inline `<script>`, no duplicate `<style>`. The generator owns all chrome.

## Main() Build Order

```js
cleanGenerated();
ensureAssets();
buildBlog(posts);
buildResearchRedirect();
buildProjects(projects);
buildAudits();
buildAbout();
buildCognitiveOS();
buildCognitiveOperator();
buildPrivacy();
buildCompoundEngineering();
buildFPEF();
buildAeCli();
buildSitemap(listed, projects);
buildLlms(listed, projects);
```