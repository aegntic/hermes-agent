# Chrome parity — menu + fonts

Session signals (2026-07): menu button inconsistency; fonts don’t match; **Space Grotesk banned** on Cos hero (“Most agents are chatbots…”) — use Satoshi or Helvetica.

## Canonical sources

| Surface | Nav markup | Nav CSS | Fonts link |
|---------|------------|---------|------------|
| Home | `index.html` | inline in `index.html` | head link |
| Generated | `scripts/build-site.mjs` `shell()` | `public/site.css` | shell head |
| Cognitive OS | `public/cognitive-os.html` (+ `/cognitive-os/index.html`) | inline + menu block | Cos head |
| Operator | `public/cognitive-operator/index.html` | inline + menu block | Operator head |

All must produce the **same pill** and **same font files**.

## MENU pill HTML (order is the bug)

```html
<button type="button" class="nav-menu-btn" id="menuBtn" …>
  <span class="nav-menu-btn-text">
    <span class="menu-label">Menu</span>
    <span class="menu-close">Close</span>
  </span>
  <span class="nav-menu-btn-icon" aria-hidden="true">
    <!-- two dots SVG -->
  </span>
</button>
```

Wrong: icon span **before** text span.

Open state: `.menu-close` → `transform: translateY(0)` only (never `translate(-50%, 0)`).

## Fonts (authoritative)

```html
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link href="https://api.fontshare.com/v2/css?f[]=satoshi@500,600,700&display=swap" rel="stylesheet">
```

| Role | Stack |
|------|--------|
| Body / UI | `'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif` |
| Display / hero / section headings | `'Satoshi', 'Helvetica Neue', Helvetica, Arial, sans-serif` |

**Do not use Space Grotesk** anywhere on aegntic.ai product pages. User rejected it on Cos headline.

## Cos + Operator

Replace any:

```html
<a class="nav-back" href="…">← aegntic.ai</a>
```

with full menu pill + `#site-menu` + toggle/close JS. First-class product routes, not detached microsites.

## Verify (after build)

```bash
for f in index.html public/blog/index.html public/cognitive-os/index.html public/cognitive-operator/index.html; do
  grep -A8 'id="menuBtn"' "$f" | head -10
done
# no Space Grotesk; Satoshi or Helvetica on display
rg -n "Space Grotesk" index.html public/cognitive-os public/cognitive-operator public/site.css || true
rg -n "Satoshi|fontshare" index.html public/cognitive-os/index.html public/cognitive-operator/index.html
```

## Related

- Parent skill dual-chrome section
- `references/cognitive-operator-integration.md`
- `references/product-first-home.md`
