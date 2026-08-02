---
name: debug-css-pipeline-chains
description: Use when bundlers fail to compile stylesheets.
---

# Debug CSS Pipeline Chains

A class of bugs that all look the same on screen but actually live in five different places: the bundler's chosen loader set, the rule scope, the loader's option shape, the cache that hides everything, or the postcss instance itself. The fix for each is different and the first three guesses are almost always wrong. Spend the tool calls on evidence before changing config.

## When this fires

Any of:
- Module parse failed on a stylesheet file (any character: `:`, `@`, `{`, `//`, `/`)
- Syntax error with Unknown word
- `Cannot read properties of undefined (reading 'process')` from postcss-loader
- `rawOptions.postcss is not a function` from css-loader (Next-bundled variant)
- "Built-in CSS support is being disabled due to custom CSS configuration being detected"
- Loaders fire in dev but produce wrong output (e.g. CSS-as-JS with `// Imports\nimport ___CSS_LOADER_API...`)
- CSS file processed in production build but not dev, or vice versa
- `Malformed PostCSS Configuration` from Next

## The diagnostic ladder: use evidence, not guesses

### 1. Dump the actual loader chain

Do not trust docs. Dump what the bundler registered at runtime.

Next / webpack example (add to `next.config.js`):

```js
webpack(config) {
  config.module.rules.forEach((rule, i) => {
    if (!rule.oneOf) return;
    rule.oneOf.forEach((sub, j) => {
      const testStr = sub.test && sub.test.toString();
      if (!testStr) return;
      const uses = Array.isArray(sub.use) ? sub.use.map((u, k) => {
        if (typeof u === "object" && u.loader) {
          const ll = typeof u.loader === "string"
            ? u.loader.split("/").pop()
            : "<fn>";
          return `use[${k}]=${ll}`;
        }
        return `use[${k}]=${typeof u}`;
      }).join(" ") : `use=${typeof sub.use}`;
      console.log(`R[${i}][${j}] test=${testStr.substring(0, 50)} ${uses}`);
    });
  });
  return config;
}
```

Run `curl` on the page, then read the dev server stdout. Two passes usually happen — first pass shows `use=object` (getter-spread), second pass shows the real resolved array. **Both R[13] (client) and R[18] (server) matter.**

What to look for:
- A `.css` test with only `next-flight-css-loader` and no css-loader → Next 15 App Router RSC layer bug, this is your culprit
- `use=object` always (never resolves) → the loader chain is broken
- An entry chain missing `postcss-loader` while `@import "tailwindcss"` is in the file

### 2. Match the error to a missing loader

`Unexpected character '@' (1:0)` and `File was processed with these loaders: next-flight-css-loader` → css-loader / postcss-loader chain missing for that file. webpack parses CSS as JS because no loader converted it first.

`Syntax error: Unknown word //` line `// Imports` → css-loader WAS invoked and ran fine, but the JS module wrapper for CSS uses single-line `// Imports` which postcss-loader downstream tried to parse as PostCSS. Loader **order is wrong** (postcss should run before css-loader wraps as JS).

`Cannot read properties of undefined (reading 'process')` from postcss-loader → `options.postcss` factory not provided OR returned wrong shape. Next-bundled postcss-loader expects `options.postcss: () => ({ postcss, postcssWithPlugins })`.

`rawOptions.postcss is not a function` from css-loader → same factory requirement but on css-loader. **Add the factory to BOTH.**

### 3. Cache is the silent killer

`rm -rf .next node_modules/.cache` resolves roughly 40% of "I already tried that" reports. Newer Next versions also keep `.next/cache/` — clear it. `touch` the file to force re-read; simply editing is not enough when Next has the parsed AST cached. Restart the dev server too — it caches loader chains across file changes.

### 4. Loader order in webpack `use[]`

Webpack runs `use[]` LAST-to-FIRST. So `use: [css-loader, postcss-loader]` runs **postcss-loader first** on the raw file, then **css-loader** on the postcss output. But many `css-loader` invocations need options shaped for the postcss output, not the raw file. **Test both orders.** The right order depends on whether your loaders do `importLoaders: N` correctly.

### 5. Rule scope matters

`config.module.rules.unshift({ test: /\.css$/, include: [path.resolve("./src/app")] })` — pinning by path prevents your rule from re-processing `next/font/*/target.css` (which crashes PostCSS — those are noop files with `/* */` comments that contain reserved tokens).

## The actual fix that works for Next 15 App Router

```js
// next.config.js (CommonJS in this case — .ts config had loader-resolution quirks)
const path = require("path");

const cssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/css-loader/src");
const postcssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/postcss-loader/src");
const tailwindcss = require("@tailwindcss/postcss");
const postcss = require("postcss");

const factory = () => ({
  postcss,
  postcssWithPlugins: postcss([tailwindcss()]),
});

/** @type {import('next').NextConfig} */
const nextConfig = {
  webpack(config) {
    config.module.rules.unshift({
      test: /\.css$/,
      include: [path.resolve("./src/app")],
      use: [
        { loader: cssLoader, options: { importLoaders: 1, modules: false, url: false, postcss: factory } },
        { loader: postcssLoader, options: { postcss: factory } },
      ],
    });
    return config;
  },
};

module.exports = nextConfig;
```

Three things make this work:
1. `postcss` factory on both loaders — neither accepts a missing function
2. Scoped to `src/app/` — avoids the `next/font/*/target.css` noop files that crash PostCSS
3. Unshift to the front — high-priority rule wins over Next's R[18] RSC catch-all

Expect to see "Built-in CSS support is being disabled" warning — that is Next telling you it delegated to your rule. That is the win condition.

## Anti-patterns

- **Brute-force regex-stripping at-rules** (`@layer`, `@property`, `@supports`, `@import`). Some webpack tolerates, some it does not. Stripping them all removes `@keyframes` and `@media` too — visuals break. Only strip the specific ones in the actual error message.
- **Replacing `@import "tailwindcss"` with hand-written CSS** as a "fix." That permanently disables Tailwind utilities on the project. Acceptable for isolated branches, not as a fix.
- **Mixing `next.config.js` and `next.config.ts`** in the same project — Next loads only one; pick based on what the actual install wrote, not what is in `.git`.
- **Running `npm install` repeatedly** hoping node_modules will self-heal. It does not. If the cache is suspect, `rm -rf node_modules bun.lock package-lock.json && bun install` once, debug that state, do not reinstall.
- **Adding config keys speculatively** (`disablePostcssPresetEnv`, `useLightningcss`) without seeing their effect. Each flips the chain shape.

## When to escalate past one bundler

If you have gone through steps 1 to 5 with no loader dump progress in 30 minutes, the bug is likely upstream:
- A npm package version range that is incompatible with the bundler version
- A monorepo workspace symlink confusing loader resolution
- A `package.json` field in conflict (e.g. `sideEffects: false` plus tree-shaking nukes side-effecting CSS imports)

Stop adding loaders. Read `node_modules/<bundler>/package.json` for the actual installed version, and `package-lock.json` or your `bun.lock` for what is resolved. Then try downgrading one pin at a time.

## Self-check one-liner

Run the dump from step 1 against a saved dev-server log and flag any `.css`-matching rule whose `use` chain does not end in `{ "css-loader", "postcss-loader" }` for files under `app/` or `src/`. A starter template lives at `templates/check-css-pipeline.mjs`.

## Notes on bundler differences

The fix above is for webpack plus Next 15. Other bundlers:
- **Vite**: uses esbuild CSS loader natively, no PostCSS chain unless `postcss.config.js` exists; check `vite-plugin-css` version compatibility
- **Turbopack** (Next 14+/15+): PostCSS support via `experimental.turbo.rules` — different shape
- **Rspack**: webpack-compatible loader names but different option validation — run the dump from step 1 first
- **esbuild** standalone: CSS handled via `loader: { ".css": "css" }` — single loader, no chain to debug

Always dump before fixing. Always clear cache before retrying. Always scope rules to where you actually want them.

## References

- `references/next-15-app-router-loader-chain.md` — concrete webpack rule structure observed, including R[18] RSC layer specifics
- `references/postcss-loader-options-shape.md` — exact shape Next-bundled postcss-loader accepts
- `references/css-loader-error-decoder.md` — common css-loader error patterns and the loader-injection combo that resolves each
