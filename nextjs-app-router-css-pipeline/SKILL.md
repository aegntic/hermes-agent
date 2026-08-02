---
name: nextjs-app-router-css-pipeline
description: Fix Next 13+ App Router CSS parse errors.
---

# Next.js App Router CSS pipeline — the unfixable one until you understand this

If you have spent four hours on "Module parse failed: Unexpected character @ (1:0)" while working on a Next.js App Router project, stop trying config permutations and read this first.

## The 30-second mental model

In Next 13+ App Router, every CSS import in app/** is matched by next/dist/build/webpack/config/blocks/css/index.js. There are two CSS rule groups:

- RSC layer (reactServerComponents): chain is [next-flight-css-loader] ONLY. Returns a hash placeholder for HMR. No css-loader, no postcss-loader, no Tailwind.
- client/server non-RSC layer: full chain [client-style-loader, css-loader, postcss-loader].

If your CSS contains @import "tailwindcss", @theme, @layer, or @property, the RSC layer is what tries to parse it. It only has next-flight-css-loader, which doesn't understand at-rules. Webpack falls through to its default JS parser. Boom: "Unexpected character @ (1:0)".

This is the underlying bug for every variant of this error across Next 13/14/15. There is no PostCSS config option, postcss.config.* location, lightningcss toggle, experimental.disablePostcssPresetEnv flag, downgrade, or next.config.js hack that reliably fixes it. Next has been reworking the App Router CSS chain across versions and not all combinations are stable.

## The loader chain — what really happens

1. next/dist/build/webpack/config/blocks/css/index.js builds a list of oneOf rules.
2. For an app/globals.css import, the matching rule is (RSC layer):
   ```
   {
     test: regexCssGlobal,
     issuerLayer: APP_LAYER_RULE,
     use: [
       { loader: "next-flight-css-loader", options: { cssModules: false } },
       ...getGlobalCssLoader(ctx, lazyPostCSSInitializer),
     ],
   }
   ```
3. getGlobalCssLoader is in loaders/global.js. It returns either [lightningcss-loader] (if experimental.useLightningcss is true) or [css-loader, postcss-loader] (default).
4. The bug: in Next 15.0+, the ...getGlobalCssLoader(...) spread is evaluated before the rest of the rule is constructed, and the spread often returns [] for RSC layer because ctx.isClient is false. The dev-mode then falls back to next-flight-css-loader alone.
5. Webpack reads use: [] as a list. It runs loaders RIGHT-TO-LEFT. So use: [cssLoader, postcssLoader] means postcss runs first (right entry), css runs last (left entry). The reverse is true for use: [postcssLoader, cssLoader].

## Fixes that do not work (tried, verified)

- postcss.config.js / postcss.config.mjs / postcss.config.cjs (CommonJS, ESM, or both)
- "postcss": { "plugins": {...} } in package.json
- experimental.useLightningcss: true/false
- experimental.disablePostcssPresetEnv: true
- experimental.optimizeCss: true (Next 14)
- Downgrading to Next 14
- Adding @import resolution via postcss-import
- Renaming globals.css to globals.module.css
- Moving the import to a "use client" component
- Pre-baking the CSS to a static globals.processed.css with @layer / @property / @supports stripped (silences the error but loses animation/media-query support)

## Fixes that DO work

### Option A: Force-wire the loader chain in next.config.js

For app/**/globals.css only, prepend a webpack rule that runs css-loader + postcss-loader with Tailwind. Loader order in use:[] is right-to-left:

```js
// next.config.js
const path = require("path");
const cssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/css-loader/src");
const postcssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/postcss-loader/src");

module.exports = {
  webpack: (config) => {
    config.module.rules.unshift({
      test: /\.css$/,
      include: [path.resolve("./src/app")],
      use: [
        // Right-to-left order: postcss runs FIRST (right entry → webpack's last apply),
        // css-loader runs LAST. If you swap these, postcss sees the css-loader JS preamble
        // (// Imports / import ___CSS_LOADER_API_IMPORT___) and chokes on // comments.
        {
          loader: postcssLoader,
          options: {
            postcss: () => ({
              postcss: require("postcss"),
              postcssWithPlugins: require("postcss")([require("@tailwindcss/postcss")()]),
            }),
          },
        },
        {
          loader: cssLoader,
          options: {
            importLoaders: 1,
            modules: false,
            url: false,
            // css-loader requires postcss option as a function. Do not omit it.
            postcss: () => ({
              postcss: require("postcss"),
              postcssWithPlugins: require("postcss")([require("@tailwindcss/postcss")()]),
            }),
          },
        },
      ],
    });
    return config;
  },
};
```

The exact pattern: BOTH loaders need options.postcss as a function — css-loader calls rawOptions.postcss() internally. Both need the same factory body.

The exact order: use: [cssLoader, postcssLoader] is CORRECT (webpack processes RTL → postcss first on raw CSS, then css-loader converts to JS module). use: [postcssLoader, cssLoader] is BROKEN — postcss then sees css-loader's "// Imports" JS preamble and chokes.

### Option B: Drop Tailwind v4 for the affected route

If only one route uses heavy CSS (e.g. a creative demo page with custom animations), keep Tailwind off the global CSS for that route's build:

- src/app/globals.css is stripped to plain CSS — design tokens, custom classes. Zero @import "tailwindcss", no @theme, no @layer, no @property, no @supports.
- All Tailwind utility classes used elsewhere on the site have to be inlined or moved to a static utility class set inside globals.css.
- Tradeoff: you lose the full aedex.ing terminal retheme on other pages. Acceptable when you're iterating on a single feature.

### Option C: Migrate to Tailwind v3 (the right long-term answer)

Tailwind v3 + autoprefixer uses an entirely different (and well-supported) postcss pipeline. v3 doesn't emit @layer / @property / @supports in compiled output. The whole App Router CSS chain just works with v3. The migration is mechanical:

```
- "@tailwindcss/postcss": "^4"
- "tailwindcss": "^4"
+ "autoprefixer": "^10"
+ "postcss": "^8"
+ "tailwindcss": "^3"
```

tailwind.config.js and postcss.config.js need to be the v3 form. If you cannot downgrade, the in-app webpack rule in Option A is the path.

## Debugging — concrete commands

```bash
# 1. Verify what is actually in the file the dev server is reading
head -1 src/app/globals.css
head -3 src/app/layout.tsx

# 2. Check if a stale .next is masking the truth
rm -rf .next node_modules/.cache

# 3. Confirm the dev server is using the right Next version
grep '"version"' node_modules/next/package.json | head -1

# 4. Look for stale .next-* dirs in the project root
find . -maxdepth 2 -name "*.processed.css" -o -name "globals.processed.css" 2>/dev/null
```

## Reference files

- references/next-version-compat.md — known-good Next + Tailwind combos
- templates/next-config.tailwind-v4-fix.js — drop-in next.config.js for the App Router + Tailwind v4 case
