# Ditto Compiler Alternative Capture Pipeline

**When to consider:** User wants a deterministic, high-fidelity Next.js clone of a live site for validation, analysis, or shipping — **not** an aesthetic-blanks template with `{%part%}` components.

## Ditto vs Parts Cloner

| Aspect | website-parts-cloner | ditto.site compiler |
|--------|---------------------|---------------------|
| **Output** | Part* component kit (PartText, PartImage, PartMotion…) + design tokens | Concrete Next.js App Router app with Tailwind + extracted `content.ts` |
| **Browser** | CloakBrowser only (mandated) | Playwright (Chromium) — direct launch |
| **Fidelity** | Layout + motion DNA, stripped of brand | Pixel-faithful clone: exact CSS, hover/focus states, scroll reveals, video/canvas |
| **Multi-page** | Scaffolded from IA graph (user decides routes) | Captured automatically — every route visited becomes a page |
| **Motion** | Documented DNA → `PartMotion` presets | Reverse-engineered to `DittoMotion` runtime + per-node `data-ditto-id` anchors |
| **Interactions** | Generic pattern map (slider/tabs/accordion) | Exact hover/focus recipes captured per-node + focus outlines |
| **Assets** | PartImage upload zones + style prompts | All assets downloaded (images, SVG, video, fonts, CSS) — 0 missing |
| **Use case** | Reusable blank for `aegntic/aesthetic-blanks` | Validation, regression testing, shipping a clone, parts harvesting |

## Pipeline (ditto)

```bash
# Single page
npx tsx compiler/src/cli.ts --url https://example.com/page --interactions --motion --dense --screenshots --out ./out/site

# Multi-page (run per route; all merge into same output folder)
npx tsx compiler/src/cli.ts --url https://example.com/home --interactions --motion --dense --screenshots --out ./out/site
npx tsx compiler/src/cli.ts --url https://example.com/work --interactions --motion --dense --screenshots --out ./out/site
npx tsx compiler/src/cli.ts --url https://example.com/about --interactions --motion --dense --screenshots --out ./out/site
```

Flags used in this session:
- `--interactions` — Stage 4: capture hover/focus states + recognized patterns (tabs, accordions, carousels, disclosures)
- `--motion` — Stage 5: capture WAAPI animations, rotating text, CSS @keyframes, scroll reveals
- `--dense` — Capture 9 viewport widths (375–2560) for size inference, not just 4 band widths
- `--screenshots` — CDP full-page screenshots per viewport (gitignored in capture dir)
- `--out` — Predictable `<outDir>/<siteName>/{app,.clone}` layout

## Output Structure

```
out/spatzek/
  app/                      # Next.js App Router project (deliverable)
    src/app/
      page.tsx              # Home route
      about/page.tsx        # About route (auto-created)
      work/page.tsx         # Work route (auto-created)
      layout.tsx            # Root layout with metadata, OG, icons
      globals.css           # Tailwind + design tokens
      ditto.css             # Fidelity CSS (captured layout not expressible in Tailwind)
      content.ts            # Semantic content extracted from repeated regions
      components/           # Reusable components (Tile, ProductCard, Logo, Icons, Illustrations)
      sections/             # Page sections (Hero, Team, Clients, Skills, etc.)
      svgs/                 # Hoisted inline SVGs
      ditto/                # Runtime: DittoMotion (scroll reveals, WAAPI replay)
      ditto-meta.ts         # Delivered-app anchor metadata
    public/
      assets/cloned/        # All downloaded assets (images, video, fonts, favicons)
  .clone/                   # Working artifacts (gitignored)
    source/
      capture/capture-result.json
      interaction.json      # Hover/focus recipes per node
      motion.json           # Reveals, WAAPI, rotators, marquees
      normalized-dom/       # Per-viewport DOM snapshots
      screenshots/          # CDP full-page PNGs
      assets-store/         # Raw downloaded asset files
```

## Quality Signals (from this session)

| Signal | Result |
|--------|--------|
| Multi-page IA | 3 routes captured (Home, Work, About) → 3 Next.js pages |
| Hover states | 3 hover / 208 focus (Home), 1/142 (Work), 1/127 (About) |
| Motion | 1 reveal (Home), 0 (Work), 2 reveals (About) |
| Assets | 54/172/100 downloaded — **0 missing** |
| Breakpoints | Discovered: 768, 1024, 1025 |
| Build | `npm install --include=dev && env -u NODE_ENV npm run build` ✅ green |
| Typecheck | `npm run typecheck` ✅ pass |

## Gotchas Fixed This Session

1. **Playwright Chromium not installed** — browser-gated tests (canvas raster, CDP screenshot, envShim in-browser) failed. Fix:
   ```bash
   npx playwright install chromium           # full browser (~174 MiB) → chromium-1228
   npx playwright install chromium-headless-shell  # (~104 MiB) → chromium_headless_shell-1228
   ```
   The headless-shell is what the test suite actually launches (`chromium_headless_shell-1194` in error message). Install both.

2. **Headless-shell executable name** — Playwright expects `headless_shell` binary at `chromium_headless_shell-XXXX/chrome-linux/headless_shell`. The downloaded v1228 uses `chrome-headless-shell-linux64/chrome-headless-shell`. Workaround:
   ```bash
   mkdir -p ~/.cache/ms-playwright/chromium_headless_shell-1194/chrome-linux
   ln -sf ~/.cache/ms-playwright/chromium_headless_shell-1228/chrome-headless-shell-linux64/chrome-headless-shell \
          ~/.cache/ms-playwright/chromium_headless_shell-1194/chrome-linux/headless_shell
   cp ~/.cache/ms-playwright/chromium_headless_shell-1228/chrome-headless-shell-linux64/v8_context_snapshot.bin \
      ~/.cache/ms-playwright/chromium_headless_shell-1194/chrome-linux/
   ```

3. **NODE_ENV=production in shell** — `npm install` skips devDependencies. Always run inside the output app:
   ```bash
   npm install --include=dev
   env -u NODE_ENV npm run build
   ```

## When to Choose Ditto Over Parts Cloner

- User says "clone this site" / "compile to Next.js" / "validate fidelity" / "get all transitions and hover animations"
- Need exact pixel fidelity + downloaded assets for shipping or regression
- Want semantic `content.ts` extraction for rebranding (exact copy bank)
- Multi-page capture where IA should be discovered automatically
- Don't need `{%part%}` template components or design-token abstraction

## When to Choose Parts Cloner

- Building a new top-level blank for `aegntic/aesthetic-blanks`
- Need reusable Part* kit (PartText prompts, PartImage style prompts, PartMotion presets)
- User says "aesthetic-blanks", "parts-clone", "generic template", "strip brand"
- Motion DNA documentation for later brand rebrand passes

## Hybrid: Ditto Capture → Parts Cloner Scaffold

If you have a ditto capture and want to make a blank from it:
1. Use ditto capture artifacts (`.clone/source/`) for IA graph, motion timeline, tokens
2. Run pass-2 nuance capture (`deep_nuance.py`) on the live site for measured tokens
3. Rsync closest quality blank (reformcollective/wondermakers/lorikeetcx)
4. Rewrite pages/routes to match ditto IA, map motions to PartMotion types

This avoids re-crawling with CloakBrowser when ditto already did the heavy lift.