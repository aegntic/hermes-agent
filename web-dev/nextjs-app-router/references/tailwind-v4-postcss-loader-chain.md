# Tailwind v4 + Next.js 15 App Router: PostCSS Loader Chain Pitfalls

## Symptom

```text
Module parse failed: Unexpected character '@' (1:0)
File was processed with these loaders:
 * ./node_modules/next/dist/build/webpack/loaders/next-flight-css-loader.js
You may need an additional loader to handle the result of these loaders.
> @import "tailwindcss";
```

`globals.css` (in `src/app/`) fails to compile as if PostCSS were bypassed. Webpack only sees `next-flight-css-loader`, no `postcss-loader`, no `css-loader`.

## Root cause candidates (check in this order)

1. **Damaged `node_modules`** from a partial mid-session install (e.g. `npm install X --save-dev` between `npm run dev` cycles wiped tree and re-added sparsely). The config IS correct; the loader chain can't initialize because the plugin isn't fully present.
   - **Diagnostic:** `ls node_modules | wc -l` — a healthy Next 15 install shows ~7000–8000 packages. A damaged tree shows hundreds.
   - **Diagnostic:** `ls node_modules/.bin/` — should include `next`, `postcss`, and ideally `tailwindcss`. Missing tailwindcss binary → package tree incomplete.
   - **Fix:** `rm -rf node_modules package-lock.json && bun install` (or `npm ci` / `pnpm install` — match what the repo declared). Then `rm -rf .next && npm run dev`.

2. **Wrong postcss config filename.** Next 15 looks for, in order: `package.json#postcss`, `.postcssrc.json`, `.postcssrc.js`, `.postcssrc.mjs`, `postcss.config.json`, `postcss.config.js`, `postcss.config.cjs`, `postcss.config.mjs`. **Empty or mismatched file → silently no config.**
   - **Verify it's loaded:** Next prints no diagnostic on missing config. The only signal is the parse error above. Try `node -e "import('./postcss.config.js').then(m => console.log(JSON.stringify(m.default)))"` — if this throws or returns undefined, the config isn't parseable.

3. **Plugin value must be object, not array.** Next's loader accepts:
   ```js
   { plugins: { "@tailwindcss/postcss": {} } }   // ✓
   { plugins: ["@tailwindcss/postcss"] }         // ✗ Malformed PostCSS Configuration
   ```
   The Tailwind v4 README shows array form — that's the PostCSS CLI form, not Next's loader form.

4. **`@tailwindcss/postcss` plugin bails on empty files.** Looking at the dumped plugin source, the `Once` hook does `if (b) return` when no `@tailwind` / `@import` / `@plugin` etc. at-rules are present. Result: postcss-loader passes through unchanged, which is fine. **But this only matters when postcss-loader is actually invoked** — see cause #1.

## Why the wrong advice exists

Old Next.js + Tailwind v3 setups sometimes hit this error and the documented workaround became "remove CSS modules, use inline styles." That advice is wrong for Tailwind v4. With v4 + `@tailwindcss/postcss`, the correct move is "verify your postcss config is wired and your `node_modules` is whole." Inline styles throw away the entire design system.

## Verification (4 steps)

After every CSS change in a Next 15 App Router project:

```bash
# 1. Healthy install
ls node_modules | wc -l   # expect ~7000+ for full tree
ls node_modules/@tailwindcss/postcss/dist/index.js  # must exist

# 2. Config loaded
node -e "console.log(JSON.stringify(require('./postcss.config.js')) if exists)"

# 3. Clean rebuild
rm -rf .next && npm run dev 2>&1 | head -20

# 4. Loader chain visible
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000
# expect 200 — when broken, error says "next-flight-css-loader.js" only
```

When all four pass, the loader chain includes postcss-loader and your `@import "tailwindcss"` resolves.
