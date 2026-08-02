# Next 15 App Router Global CSS Pipeline — Reproduction + Workaround

Class-level lesson: webpack 5 runs `use[]` array loaders **right-to-left**, NOT
left-to-right. With Next 15's RSC layer, this means the loader ORDER you write
in source is reversed at runtime. For `[cssLoader, postcssLoader]`, postcss runs
FIRST (consumes raw CSS), then css-loader converts postcss output to a JS module.

## Reproduction

Setup: Next.js 15.x + Tailwind v4 (`@import "tailwindcss"` in `globals.css`).
`npm run dev` returns 500 on every App Router page:

```
⨯ ./src/app/globals.css
Module parse failed: Unexpected character '@' (1:0)
> @import "tailwindcss";
| /* ─── Design Tokens ───
Import trace for requested module:
    ./src/app/globals.css
    ./src/app/layout.tsx
```

### Diagnose

Add a dump rule in `next.config.js` to inspect the loader chain:

```js
webpack: (config) => {
  config.module.rules.forEach((rule, i) => {
    if (!rule.oneOf) return;
    rule.oneOf.forEach((sub, j) => {
      const testStr = sub.test && sub.test.toString();
      if (!testStr || !testStr.includes("css")) return;
      const uses = Array.isArray(sub.use)
        ? sub.use.map((u, k) => {
            if (typeof u === "object" && u.loader) {
              const ll = typeof u.loader === "string"
                ? u.loader.split("/").pop()
                : "<fn>";
              return `use[${k}]=${ll}`;
            }
            return `use[${k}]=${typeof u}`;
          }).join(" ")
        : `use=${typeof sub.use}`;
      console.log(`R[${i}][${j}] test=${testStr.substring(0, 50)} ${uses}`);
    });
  });
  return config;
}
```

You'll see:
- Client bundle (R[13]): full chain with `next-flight-css-loader` + `mini-css-extract` + `css-loader` + `postcss-loader`
- Server bundle (R[18]): only `next-flight-css-loader` for App Router global CSS rule

`next-flight-css-loader` returns a hash placeholder for HMR, but webpack's JS parser
sees the raw CSS bytes first and crashes on `@` or `:` characters. Tailwind v4
emits `@layer`/`@property` declarations that the chain doesn't process.

## Workaround (proven)

```js
// next.config.js
const path = require("path");

const cssLoader = path.resolve(
  "./node_modules/next/dist/build/webpack/loaders/css-loader/src",
);
const postcssLoader = path.resolve(
  "./node_modules/next/dist/build/webpack/loaders/postcss-loader/src",
);

module.exports = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack: (config) => {
    config.module.rules.unshift({
      test: /\.css$/,
      include: [path.resolve("./src/app")],
      use: [
        {
          loader: cssLoader,
          options: {
            importLoaders: 1,
            modules: false,
            url: false,
            postcss: () => ({
              postcss: require("postcss"),
              postcssWithPlugins: require("postcss")([
                require("@tailwindcss/postcss")(),
              ]),
            }),
          },
        },
        {
          loader: postcssLoader,
          options: {
            postcss: () => ({
              postcss: require("postcss"),
              postcssWithPlugins: require("postcss")([
                require("@tailwindcss/postcss")(),
              ]),
            }),
          },
        },
      ],
    });
    return config;
  },
};
```

## Critical detail: loader order

`use: [cssLoader, postcssLoader]` reads left-to-right in source, but webpack 5
runs them **right-to-left**. So:

| Source order | Webpack runtime order |
|--------------|------------------------|
| `use: [cssLoader, postcssLoader]` | postcssLoader runs FIRST (raw CSS), cssLoader runs SECOND (CSS → JS) — correct |
| `use: [postcssLoader, cssLoader]` | cssLoader runs FIRST (CSS → JS with `// Imports` preamble), postcssLoader chokes on JS comments — broken |

**Debugging signal for wrong order:**

```
1 | // Imports
2 | import ___CSS_LOADER_API_IMPORT___ from ".../css-loader/src/runtime/api.js";
3 | var ___CSS_LOADER_EXPORT___ = ___CSS_LOADER_API_IMPORT___(true);
```

This `// Imports` preamble is css-loader's JS module boilerplate. If you see this
in the parsed file, css-loader ran first. Swap `use[]` order.

## Critical detail: `options.postcss` factory on both loaders

`postcss-loader` requires `options.postcss: () => ({ postcss, postcssWithPlugins })`
to instantiate the postcss instance. `css-loader` ALSO calls `rawOptions.postcss()`
internally to compute the `importLoaders` chain. A bare function:

```js
postcss: () => ({
  postcss: require("postcss"),
  postcssWithPlugins: require("postcss")([require("@tailwindcss/postcss")()]),
})
```

works for BOTH loaders. Without this on `css-loader`, the loader throws:
`TypeError: rawOptions.postcss is not a function`.

## Stale `.next` cache

After changing `next.config.js` or globals CSS, `rm -rf .next` before
restarting dev server. Next 15 caches compiled CSS in `.next/server` and the
cache can hold references to deleted files (e.g., a CSS file you removed but
was still in the chain). Symptoms: "Module not found" for a file you deleted
hours ago.

## What's broken in the upstream pipeline

Next 15.4.x's RSC layer for `app/` global CSS has a regression where the chain
only contains `next-flight-css-loader` (which is for HMR placeholders, not real
CSS processing). The actual CSS processing (css-loader + postcss-loader) only
applies to client bundle. So `app/globals.css` (which is imported by server
component `app/layout.tsx`) goes through the server-side flight loader alone.

This is a regression from Next 14 where global CSS worked out of the box.

**The user has 3 paths:**

1. **Downgrade to Next 14** — last version with the legacy webpack chain that
   works with Tailwind v4 PostCSS. Easy, just `bun add next@14`.
2. **Pin Tailwind to v3** — `tailwindcss@3` with `postcss` (NOT `@tailwindcss/postcss`)
   plugin. Works on Next 15's chain because v3 doesn't emit `@layer`/`@property`.
   Heavy migration if you use v4-specific features.
3. **Use the workaround above** — minimal diff, doesn't change Next or Tailwind
   versions. Trades off: requires a custom webpack hook that needs to be
   re-applied if you upgrade Next.

## Verified working as of 2026-07-28

Branch: `whyareyoulikethis` at `social-skills/` (Next 15.3.6, Tailwind v4.3.3).
With the workaround, `GET /whyareyoulikethis` returns 200 with the doomscroll hero
rendering. Original `globals.css` had `@import "tailwindcss"` + `@theme inline`
+ 700+ lines of design tokens — the workaround handles all of it.

## Common pitfalls during debugging

1. **Loader order is reversed from reading order.** Always check the runtime
   chain by adding a dump rule.

2. **`options.postcss` is required on css-loader, not just postcss-loader.**
   If you see `TypeError: rawOptions.postcss is not a function`, the chain is
   missing postcss on css-loader.

3. **Stale `.next` cache** can hold old compilation results. Always
   `rm -rf .next` after config changes.

4. **HMR auto-restart** of dev server triggers when `next.config.js` is touched.
   New compile with new config but stale cache can produce confusing errors.
   Wait for restart, then test.

5. **Port already in use** — if you don't kill the previous dev server before
   starting a new one, the new one fails to bind and Next silently exits.
   Use `fuser -k 3456/tcp 2>/dev/null; sleep 3` between restarts.

6. **Order matters for both `use[]` AND `options.postcss` factory.** Even with
   the right source order, if `options.postcss` is missing on either loader,
   that loader throws and the chain breaks.

## Files changed for the workaround

- `next.config.js`: webpack hook adding the high-priority rule
- `src/app/globals.css`: keep Tailwind v4 directives (`@import "tailwindcss"`,
  `@theme inline`, etc.) — the hook handles them
- No other changes needed

## Files to potentially modify if stripping Tailwind from this branch

If the workaround is unstable in production and you want to keep `globals.css`
Tailwind-free:

1. Remove `@import "tailwindcss"` and `@theme inline` from `globals.css`
2. Inline all design tokens as plain CSS variables: `--background: oklch(...)`
3. Replace Tailwind utility classes (e.g. `text-sm`, `mt-2`) with explicit CSS
4. The doomscroll hero uses ZERO Tailwind utilities — only custom classes
   (`.doomscroll-hero`, `.browser-window`, `.feed`, etc.) — so it works with
   or without Tailwind

The home page (`/`) and other pages use many Tailwind utility classes
(`.btn`, `.btn-primary`, `.text-sm`, etc.) and would need explicit CSS replacements
to work without Tailwind. That's a larger refactor; the workaround above is
the cheaper path.
