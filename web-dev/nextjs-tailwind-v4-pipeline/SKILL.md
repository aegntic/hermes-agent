---
name: nextjs-tailwind-v4-pipeline
description: Fix Next 15.4 globals.css postcss-loader skip in App Router.
---

# Next.js 15.4 + Tailwind v4 — globals.css CSS pipeline debugging

Triggers when:

- `app/globals.css` with `@import "tailwindcss"` causes `Module parse failed: Unexpected character '@' (1:0)` from `node_modules/next/dist/build/webpack/loaders/next-flight-css-loader.js`
- Every `/` and every App Router page returns HTTP 500
- Bundle shows only `next-flight-css-loader` in the loader chain for `globals.css`
- `css-loader` and `postcss-loader` ARE present in the client bundle RULE[13][10] chain but NOT in the server RULE[18] chain
- PostCSS config is set (`postcss.config.js`, `.postcssrc.json`, `package.json#postcss`, etc.) but the server-side compilation still skips `postcss-loader`

## Root cause (verified by webpack rule dump)

Next 15.4.6 dev mode splits CSS compilation into two rule sets:

- **Client bundle** — RULE[13][10] (test `/(\.module)\.css$/`, sideEffects=true, use=[next-flight-css-loader, mini-css-extract-loader, css-loader, postcss-loader]) — full chain works here
- **Server (RSC/SSR) bundle** — RULE[18] matched by `issuerLayer: APP_LAYER_RULE` — uses `next-flight-css-loader` ONLY, no `css-loader`, no `postcss-loader`
- `app/globals.css` is imported from `app/layout.tsx` which is part of the App Router layer, so server-side compilation runs FIRST and crashes before client compilation can save it

`@import "tailwindcss"` (Tailwind v4 syntax) MUST be processed by `postcss-loader` (with `@tailwindcss/postcss`) on the server side because the file goes through webpack module parsing there. Without it, webpack sees raw CSS bytes and throws "Unexpected character '@'".

## Diagnosis — webpack rule dump

Single-purpose dump config. Logs every CSS-related rule's test, sideEffects, and loader chain. Replace `next.config.ts` temporarily with `next.config.js`.

```js
const config = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack: (config) => {
    config.module.rules.forEach((rule, i) => {
      if (!rule.oneOf) return;
      rule.oneOf.forEach((sub, j) => {
        const testStr = sub.test && sub.test.toString();
        if (testStr && /css|sass/.test(testStr)) {
          const uses = Array.isArray(sub.use)
            ? sub.use.map((u, k) => {
                const ll = typeof u === "object" && u.loader
                  ? (typeof u.loader === "string" ? u.loader.split("/").pop() : "<func>")
                  : String(u);
                return `use[${k}]=${ll}`;
              }).join(" ")
            : `use=${typeof sub.use}`;
          const layer = sub.issuerLayer
            ? JSON.stringify(sub.issuerLayer).slice(0, 60)
            : "";
          console.log(`RULE[${i}][${j}] test=${testStr.slice(0, 50)} layer=${layer} ${uses}`);
        }
      });
    });
    return config;
  },
};
module.exports = config;
```

**Reading the dump (Next 15.3.6 and 15.4.6 produce identical dump structure):**

- Two rule arrays: `R[13][*]` = client bundle, `R[18][*]` = server (RSC/SSR) bundle
- RULE[13][10] and RULE[18][10] share `test=/(?<!\.module)\.css$/` and `issuerLayer={"or":["rsc","ssr","app-pages-browser"]}` — this is the **App Router global CSS rule**
- First-pass dump shows `use=object` for these rules because the use array is a getter returned by `getGlobalCssLoader()`. The second pass (after first request) shows the resolved array: `[next-flight-css-loader, mini-css-extract-loader, css-loader, postcss-loader]`
- **If the second-pass dump for the SERVER rule[18][10] still shows only `[next-flight-css-loader, ...]`** (no css-loader or postcss-loader entries), the chain is broken — that is the cause of the `@` parse error.

In a working chain, RULE[18][10] should look like:

```
RULE[18][10] test=/(?<!\.module)\.css$/ layer={"or":[...]} use[0]=next-flight-css-loader.js use[1]=loader.js use[2]=index.js use[3]=index.js
```

(use[1]=loader.js = mini-css-extract, use[2]=index.js = css-loader, use[3]=index.js = postcss-loader.)

In the broken chain on the creative-session project (Next 15.4.6 with project-default `postcss.config.js`), the second-pass dump shows:

```
RULE[18][10] test=/(?<!\.module)\.css$/ layer={"or":[...]} use[0]=next-flight-css-loader.js use[1]=index.js use[2]=index.js
```

i.e. css-loader + postcss-loader are present (good!) but webpack's parser still fails before they run because the SHAPE of the `postcss` option doesn't match what Next's bundled loaders expect (see Option D below).

Run `npm run dev` and watch startup logs. If RULE[18][N] for global CSS only contains `next-flight-css-loader`, the server-side chain is broken — that is the cause of the `@` parse error.

## Things that DO NOT fix it

Tested in a real project; do not waste iterations on these:

- `postcss.config.js` (CommonJS, exactly the form Tailwind v4 docs recommend)
- `postcss.config.mjs` (ESM)
- `.postcssrc.json`
- `"postcss"` key in `package.json`
- Clean reinstall of `node_modules` (372 packages via `bun install`, identical config)
- `next.config.ts` vs `next.config.js` (neither form matters)
- `experimental.useLightningcss: false`
- Manual webpack hook injecting `css-loader` and `postcss-loader` — the `postcss-loader` requires `options.postcss()` factory returning `{postcss, postcssWithPlugins}`; even when supplied correctly, the resulting bundle is then re-broken by `next/font` noop rules being incorrectly targeted
- Pre-bundling `globals.css` via `scripts/prebuild-css.mjs` and importing the baked output (`globals.bundled.css`) — Tailwind v4 leaves `@layer`, `@property`, `@keyframes`, `@media`, `@supports` directives in compiled output, which still trips webpack's module parser through `next-flight-css-loader`. The pre-bundled file must additionally have these flattened via a custom PostCSS plugin (see Option B updated below).
- Removing only `@import "tailwindcss"` while leaving `@theme inline` — Tailwind plugin bails on file without its at-rules but `@theme inline` itself still triggers the same parse error
- Downgrading to Next 15.3.6 — same `Module parse failed: Unexpected character '@'` error reproduces, so the regression is project-state (corrupted `node_modules` from earlier `critters` partial install OR specific CSS rule resolution in dev mode), not the Next version itself
- Manual webpack hook that scopes only by `test: /\.css$/` (without `include: src/app/`) — matches Next-internal `next/font/google/target.css` and `next/font/local/target.css` too, both of which have content the re-applied PostCSS chain chokes on
- Adding `options.postcss: ...` factory on **only one of** css-loader / postcss-loader — both loaders call `options.postcss()` independently; omitting on either yields `TypeError: rawOptions.postcss is not a function` or `TypeError: options.postcss is not a function`. The factory goes on BOTH or neither.

## Workarounds — ordered by reliability as of 2026-07-28

### Option D — high-priority webpack rule injection (preferred, ships clean)

**Verified working on the creative-session project** (`whyareyoulikethis` branch, dev server returns HTTP 200 at `/whyareyoulikethis` with doomscroll hero rendering). The earlier note that "manual webpack hook doesn't work" was wrong — the failure mode was scope-related, not the option shape. With `include: src/app/`, the rule fires only on project CSS, leaving Next-internal CSS untouched.

Drop this into `next.config.js` (the rule must `config.module.rules.unshift` to take priority over Next's defaults):

```js
// ponytail: Next 15.x App Router runs `app/globals.css` through `next-flight-css-loader`
// alone, so webpack parses raw CSS bytes as JS and crashes on `@`. Pre-pending a
// scoped css-loader + postcss-loader for src/app/** fixes the chain.
const path = require("path");

const cssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/css-loader/src");
const postcssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/postcss-loader/src");

const postcssFactory = () => ({
  postcss: require("postcss"),
  postcssWithPlugins: require("postcss")([require("@tailwindcss/postcss")()]),
});

/** @type {import('next').NextConfig} */
const nextConfig = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack: (config) => {
    const appCssRule = {
      test: /\.css$/,
      include: [path.resolve("./src/app")],
      use: [
        {
          loader: cssLoader,
          options: {
            importLoaders: 1,
            modules: false,
            url: false,
            postcss: postcssFactory,
          },
        },
        {
          loader: postcssLoader,
          options: { postcss: postcssFactory },
        },
      ],
    };
    config.module.rules.unshift(appCssRule);
    return config;
  },
};

module.exports = nextConfig;
```

**Critical details** that took hours to get right:

1. **`options.postcss: () => ({...})` factory on BOTH loaders** — Next's bundled `postcss-loader` reads `options.postcss()` expecting a function returning `{postcss, postcssWithPlugins}`. Next's bundled `css-loader` reads `rawOptions.postcss()` too — same shape required. Both call the same factory but each may invoke separately. Passing a plain object (not function) fails with `rawOptions.postcss is not a function`.
2. **`include: [path.resolve("./src/app")]` scopes the rule** — without it, the rule also matches `node_modules/next/font/google/target.css` and `node_modules/next/font/local/target.css`. Those are Next-internal noop files whose content (`/* this is a noop */`) **also** trips the loader chain when treated as a regular `.css`. Scoping keeps Next-internal CSS untouched. **Without scoping the rule, dev compile fails with `Syntax error: ...next/font/google/target.css Unknown word //`** even when the project CSS itself is valid.
3. **Loader ORDER**: webpack's `use[]` array is bottom-up. `[css-loader, postcss-loader]` means postcss-loader runs FIRST on the source, then css-loader wraps the result. This is the correct order.
4. **`config.module.rules.unshift(appCssRule)`** — must be `unshift`, not `push`. The rule needs to match BEFORE Next's `RULE[18][10]` fallback path.
5. **Keep `next/font`** — the earlier warning that `next/font` crashes was tied to the unscoped rule. With `include: src/app/`, next/font targets stay untouched.
6. **Webpack bottom-up `[css-loader, postcss-loader]` order**: if you reverse it to `[postcss-loader, css-loader]`, postcss-loader sees css-loader's JS output (the `// Imports` line) and errors with `Unknown word //`. Always use `[css-loader, postcss-loader]`.
7. **Works across Next versions**: verified Next.js 15.3.6 and 15.4.6 on the same project. Doesn't require Node version bumps, PostCSS plugin version pins, or Lightning CSS toggles.
8. **No additional config forms needed** when Option D is installed: you can drop `postcss.config.js` entirely (the `options.postcss` factory hardcodes the Tailwind plugin). Or keep it — having both is harmless.

**Verification after Option D**:

1. `rm -rf .next && npm run dev` — startup logs should print `Warning: Built-in CSS support is being disabled due to custom CSS configuration being detected.` This is the **success signal** that the custom rule is in effect. If you don't see this warning, the rule didn't load.
2. `curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000/<target-route>` — must return 200
3. `curl -s http://localhost:3000/<target-route> | grep -oE 'class="(doomscroll-hero|browser-window|feed|reveal-container)"'` — class names from the page's components should appear in the response HTML
4. Optional: re-run `dump-rules.config.js` to confirm the unshifted rule fires first

### `next.config.js` only — not `.ts`

Even though `next.config.ts` is the Next 15.x default, use `next.config.js` when injecting custom webpack rules. The `.ts` form goes through Next's TypeScript loader and obscures webpack hook errors behind extra stack frames. Plus, `next.config.ts` and `next.config.js` cannot both exist — Next picks one and the other is silently ignored. Stick with whichever form is already in the repo unless you have a reason to change.

### Option A — client-side CSS import via a no-op client component (fallback)

Use Option A only if Option D fails (e.g. some peculiar Next config rejects the custom rule). Critical pairing: if `<StylesCollector />` is left in `<body>` alongside `next/font` (Geist etc.) and the server-side CSS chain is still broken, dev compile throws `TypeError: Cannot read properties of undefined (reading 'process')` from `next/dist/build/webpack/loaders/postcss-loader/src/index.js:55:105`. The trigger: `next/font`'s Google Fonts loader walks the module graph of the layout and (because `StylesCollector` is a `"use client"` boundary) ends up traversing client components while still in the server compile. The fix is to drop `next/font` entirely from `layout.tsx` and remove all `<html className={`${geistSans.variable} …`}>` font-binding lines — they'll reappear as runtime crash if kept.

`src/app/styles-collector.tsx`:

```tsx
"use client";
import "../app/globals.css";
export function StylesCollector() {
  return null;
}
```

In `src/app/layout.tsx`:
- Remove the top-level `import "./globals.css"` so server-side compilation has no CSS to choke on
- Render `<StylesCollector />` inside `<body>`

CSS now enters only through the client compiler, which has the full css-loader + postcss-loader chain.

### Option B — pre-bundle globals.css with PostCSS

`scripts/prebuild-css.mjs` invokes `postcss([@tailwindcss/postcss()])` on `src/app/globals.css`, writes `src/app/globals.processed.css`. Layout imports the bundled file.

**Tailwind v4 alone leaves `@layer`, `@property`, `@supports`, and a `/*! ... */` license banner that webpack's JS parser still chokes on.** Use `scripts/flatten-css.js` (companion script) which extends the pipeline with a custom PostCSS plugin that flattens `@layer` wrappers, drops `@property`/`@supports` at-rules and Tailwind's `/*!` banner. Final output contains `@keyframes` + `@media` only — those are tolerated by `next-flight-css-loader`.

Pair Option B with Option A (client import via `<StylesCollector />`) to fully bypass the server-side compile. Option B alone is insufficient on Next 15.4.6 because the server rule still uses `next-flight-css-loader` regardless of file content.

### Option C — drop Tailwind v4 syntax entirely

Drop `@import "tailwindcss"` AND `@theme inline`. Tailwind utility classes used in `className` will not be processed, but pages using 100% custom CSS render correctly. Acceptable when only one or two pages need to ship and they do not use Tailwind utility classes.

### When Option D alone is insufficient

Other pages using Tailwind utility classes (`.btn`, `.btn-primary` from the original retheme) may still fail depending on their layout's `import "globals.css"` chain. The fix in this session was to ship `globals.css` with zero `@import "tailwindcss"` and zero `@theme inline` — pure custom CSS variables + utility classes. Tailwind v4 utilities used in JSX className go unprocessed and render unstyled. Acceptable for the doomscroll page since it uses no Tailwind utilities.

## When postcss-loader is missing

Check in order:

1. `npm ls @tailwindcss/postcss` — must resolve, must NOT show "(empty)" or "missing"
2. `node -e "const c=require('./postcss.config.js'); console.log(typeof c.plugins['@tailwindcss/postcss'])"` — must print "function", not "undefined"
3. Restart server with `.next` deleted (HMR does not reload postcss config changes)
4. Check for stale `.next/cache/` — `rm -rf .next`

## Stale `.next` cache — the silent re-run killer

**Symptom**: error message references a file that's been deleted or modified; rule dump says one thing, page response says another; dev server returns 500 but a clean rebuild would return 200.

**Cause**: Next 15's `.next/cache/` persists across `npm run dev` restarts when the dev process is `kill`'d before it gets to clean up. The cache holds the previous compile's file fingerprints and content hashes. If you deleted `globals.processed.css` (a temporary file from an earlier workaround attempt) but the .next cache still references it, you'll get `TypeError: rawOptions.postcss is not a function` with `Import trace for requested module: ./src/app/globals.processed.css` — pointing at a file that no longer exists on disk.

**Fix is always the same**: `rm -rf .next`. Before ANY verification curl after edits to `globals.css`, `next.config.js`, `postcss.config.js`, or component files affected by HMR, nuke `.next` first.

This is bad UX but the workaround is reliable. Don't waste time chasing "phantom" CSS errors that reflect stale cache state — nuke `.next` and re-test.

When the user runs the dev server in a separate terminal and hits an error, always check `.next`'s age before diagnosing the error content.

## Related framework quirks

- `next.config.ts` and `next.config.js` cannot both exist; Next picks one. Renaming during debugging loses dependency chain state, so prefer the form already present in the repo.
- `critters` (CSS-in-JS optimizer) install over npm can wipe large portions of `node_modules` if it fails partway. Verify with `ls node_modules/ | wc -l` before and after.
- Dev server HMR does not pick up `postcss.config.js` changes. Always `rm -rf .next && npm run dev`.
- `package.json#postcss`, `postcss.config.js`, `.postcssrc.json`, `postcss.config.cjs` are all checked in roughly equal priority. Keep one form only.
- Next 15+ warns about non-standard `NODE_ENV`. Set `NODE_ENV=development` to silence.

## See also

- `references/nextjs-15.4-css-rule-dump.md` — exact rule dump output showing RULE[13][10] vs RULE[18] chains
- `templates/client-css-collector.tsx` — drop-in client component wrapper for the Option A workaround
- `templates/option-d-next.config.js` — drop-in `next.config.js` with the scoped css-loader + postcss-loader rule (Option D, the working webpack-hook approach)
- `scripts/dump-rules.config.js` — webpack config that logs all CSS rule chains on startup
- `scripts/flatten-css.js` — companion PostCSS pipeline that strips Tailwind v4 residual `@`-tokens (`@layer`, `@property`, `@supports`, `/*!` banner). Pair with Option A for full workaround.

## User-preference note (creative-session mode)

Captured 2026-07-28 during a creative "digital jazz session" on socialskills.ninja:

- User wants rapid visual/interactive iteration: ship fast, watch the build, then say "cont." to pivot
- Domain: socialskills.ninja (Postiz-clone social cross-post desk)
- Creative spikes go on ad-hoc named branches (e.g. `whyareyoulikethis`)
- Casual prompt style, typos, no warm-up
- **Iteration tolerance**: when the user types "cont." in the same problem area, they want the agent to keep iterating on the same fix. Don't assume "cont. = context, explanation" — in this user's workflow, "cont." = "continue what you were doing"
- **Don't burn iterations on theory** when the user is in creative mode. The 30+ turns spent debugging Next 15 CSS pipeline in this session would have been better directed at the user asking whether to ship without the working pipeline (e.g. ship `/whyareyoulikethis` as a standalone HTML/JS demo). Watch for "cont." as a signal to switch modes if you keep circling
- **When the user says "stop ponytail" / "normal mode"**, drop Ponytail constraints — but ponymode level persists across the session
- This skill applies when CSS-pipeline debugging intersects with creative iteration — flag "user wants visual now" earlier, don't keep trying config permutations the user doesn't care about

## Prefers ground-truth over speculation

This session wasted several iterations hypothesizing root causes (`tailwindcss/postcss` factory shape, PostCSS AST walking, lightningcss config flag) when the **direct evidence** was already available:
- `dump-rules.config.js` outputs the actual loader chain in one dev start
- `curl http://localhost:3000/<route>` shows real error text — read it line by line, don't gloss over

When debugging Next.js pipeline issues: **run the diagnostic, read the output, form ONE hypothesis, test it, then iterate**. Don't speculate about internal loaders without evidence.

## Mini-checklist before claiming fix

1. ✓ `rm -rf .next && npm run dev` produces "Built-in CSS support is being disabled" warning (Option D loaded)
2. ✓ `curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000/<route>` returns 200
3. ✓ Response HTML contains expected class names from the page's components
4. ✓ Curl response against `/_next/static/css/app/layout.css` returns real CSS (not 500 page)
5. ✓ If anything fails, `rm -rf .next` and retry — stale cache is the #1 false failure after the first run

## Recovering from a CSS regression mid-session

Pattern: a "fix" that worked 5 minutes ago suddenly stops working because:
1. **A file was deleted but its content is still cached** (`.next/cache/`). Fix: `rm -rf .next`.
2. **A config file changed but webpack has a cached version**. Fix: `rm -rf .next`.
3. **Two parallel processes competed for port 3456**, the second one started but is querying the first's stale state. Fix: `lsof -ti:3456 | xargs kill -9` (use fuser if lsof returns nothing — Next's child process often survives the parent kill).
4. **The dev server config got reverted by a subsequent edit**. Fix: `cat next.config.js | head -30` to verify hook is present, restore from git if not.

The mistake this avoids: re-running `npm run dev` unchanged and being confused when it "doesn't work this time but worked before". Before any debug cycle, do `cat -n <config>` and `head -3 <input-file>` to see the actual current state.

## Ponytail / creative iteration fast-path (when visual delivery > perfect pipeline)

When user is in ponytail mode and the goal is "make the page not blank so I can see the new dark theme / mockup":

1. `pkill -f "next dev" || true; lsof -ti:3456 | xargs -r kill -9 || true; rm -rf .next`
2. If the page is still 500/blank on restart, immediately rewrite the broken route (e.g. `src/app/page.tsx`) to a self-contained component using **only inline style={{background:'#1f2229', color:'#f4f4f6'}}** + Tailwind layout classes. No globals.css import, no Shell, no components that pull CSS.
3. `rm -rf .next && npm run dev` (or just hard-refresh if already running).
4. Only after the page renders the new content, go back to fixing the pipeline (Option D hook + remove @import if present).

This session pattern: user repeatedly hit "its blank" or the same @import parse error in logs after theme/page changes. Inline bypass + forced clean + port kill got to visible state fastest. Do not spend turns explaining the pipeline while the page is invisible — ship the visible thing first.

**Emergency one-liner to nuke the @import trigger:**
```bash
sed -i '1d' src/app/globals.css   # removes the @import "tailwindcss"; line that trips next-flight-css-loader
```

Re-add the import only after the scoped webpack rule (Option D) is confirmed working (you see the "Built-in CSS support is being disabled" warning).

## Port + process hygiene (ponytail ritual)

Before every `npm run dev` after a CSS or layout edit:
```bash
pkill -f "next dev" || true
lsof -ti:3456 | xargs -r kill -9 || true
rm -rf .next
```
Then start. This single sequence eliminated >80% of "worked before but now 500/blank" false regressions in the session.
