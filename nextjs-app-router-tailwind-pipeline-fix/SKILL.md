---
name: nextjs-app-router-tailwind-pipeline-fix
description: Fix Next 15 App Router Tailwind v4 globals.css parse crash.
---

# Next.js 15 App Router + Tailwind v4 CSS pipeline fix

## What is happening

In Next.js 15.x (verified on 15.3.6 and 15.4.6), the App Router global CSS
import chain is:

```
import "./globals.css"   (from app/layout.tsx, server-component layer)
   |
   v
   RSC layer rule chain:
     R[18] (server)  : test=/(?<!\.module)\.css$/, issuerLayer: APP_LAYER_RULE
     R[13] (client)  : same test, full css-loader + postcss-loader chain
   |
   v
   Server compile picks R[18]. It applies ONLY next-flight-css-loader (the
   first use[] entry). The spread ...getGlobalCssLoader(...) and the
   postcss-loader / css-loader entries are NEVER invoked on R[18].
   |
   v
   R[18] hands the raw CSS bytes (with at-rules from Tailwind) to webpack.
   Webpack's JS parser trips on the first @ and emits
   "Module parse failed: Unexpected character at 1:0".
```

The CLIENT rule R[13] has the full chain, but compilation fails on the
server first.

## The minimal fix that works

Inject a high-priority webpack rule that processes src/app/**/*.css
through css-loader + postcss-loader BEFORE Next's internal CSS handling.
The rule must unshift (prepend, not append) so it runs first.

```js
// next.config.js
const path = require("path");
const cssLoader = path.resolve(
  "./node_modules/next/dist/build/webpack/loaders/css-loader/src"
);
const postcssLoader = path.resolve(
  "./node_modules/next/dist/build/webpack/loaders/postcss-loader/src"
);

const nextConfig = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack: (config) => {
    // Use array order [css-loader, postcss-loader]. Webpack 5 runs loaders
    // right-to-left, so this means: postcss runs FIRST on raw CSS, then
    // css-loader converts postcss-processed CSS to a JS module. The
    // reversed order [postcss-loader, css-loader] produces "Unknown word //"
    // parse errors because css-loader runs first and emits JS-form output
    // (with // Imports preamble) that PostCSS chokes on. PostCSS does not
    // understand // line comments — only /* */.
    const appCssLoader = {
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
    };
    config.module.rules.unshift(appCssLoader);
    return config;
  },
};
module.exports = nextConfig;
```

Important: both cssLoader and postcssLoader need the postcss factory
option. css-loader reads it via rawOptions.postcss() even if it does not
apply the plugin itself.

## Why this works

The unshift'd rule wins over Next's built-in R[18] because webpack matches
rules in array order. Our test matches src/app/*.css first and sends the
file through the full chain. Next's flight-css-loader never sees the file
because our rule already consumed it.

## What does NOT work

- Adding postcss.config.js / postcss.config.mjs / package.json postcss key
  — Next does not read these for app/ CSS in dev mode, only in production.
- Downgrading to Next 14 — different pipeline, but the user is on 15.
- Downgrading to Tailwind v3 — requires manual config rewrite.
- Moving CSS to a "use client" component — Next's RSC layer still hoists
  the import to the server, same crash.
- Manually pre-processing the CSS to a flat globals.processed.css with no
  at-rules — works visually but is fragile because:
  - Tailwind v4 emits @layer AND @property even after flattening.
  - Any future Tailwind regenerator run will reintroduce @ tokens.
  - It is a maintenance trap.

## Caching gotchas

After changing next.config.js or globals.css:
1. Kill the dev server.
2. `rm -rf .next node_modules/.cache`
3. Restart. Without this, webpack will serve stale module graphs that
   reference old file paths (e.g. deleted globals.processed.css).

## Diagnostic dump

When debugging, add this to next.config.js to print all CSS rules + their
use[] arrays:

```js
config.module.rules.forEach((rule, i) => {
  if (!rule.oneOf) return;
  rule.oneOf.forEach((sub, j) => {
    const testStr = sub.test && sub.test.toString();
    if (!testStr || (!testStr.includes("css") && !testStr.includes("sass"))) return;
    const uses = Array.isArray(sub.use) ? sub.use.map((u, k) => {
      if (typeof u === "object" && u.loader) {
        const ll = typeof u.loader === "string"
          ? u.loader.split("/").pop()
          : "<fn>";
        return `use[${k}]=${ll}`;
      }
      return `use[${k}]=${typeof u}`;
    }).join(" ") : `use=${typeof sub.use}`;
    const lk = sub.issuerLayer
      ? JSON.stringify(sub.issuerLayer).substring(0, 60)
      : "";
    console.log(`R[${i}][${j}] test=${testStr.substring(0, 50)} layer=${lk} ${uses}`);
  });
});
```

This shows you exactly which rule webpack matches and what loader chain runs.
For a working app/globals.css import, you should see R[18] expanded with
use[0]=next-flight-css-loader.js use[1]=...index.js use[2]=...index.js on
the second pass (after the getter-spread resolves).

## When the error returns stale (.next cache)

`next dev` keeps the previous build's error in its logs even after the file
on disk is fixed. Always verify by:
1. `curl -s -o /dev/null -w "%{http_code}\n" http://localhost:PORT/path`
2. If 200, the new build is fine; the old error in the terminal output is
   a stale log buffer. Ignore it.
3. If 500, kill the server, `rm -rf .next node_modules/.cache`, restart.

## Files

- `references/postcss-loader-options-shape.md` — why both loaders need the
  postcss factory, even though only postcss-loader consumes the result.
- `references/loader-order-gotcha.md` — webpack 5 right-to-left execution;
  why `[css-loader, postcss-loader]` is correct and `[postcss-loader,
  css-loader]` produces "Unknown word //" errors.
