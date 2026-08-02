---
name: nextjs-tailwind-css-pipeline-fix
description: Fix Next 15 globals.css dev 500 from next-flight-css-loader.
---

# Next.js 15 App Router Tailwind v4 CSS pipeline fix

## Trigger symptoms

```
Module parse failed: Unexpected character '@' (1:0)
> @import "tailwindcss";

Module build failed: ...rawOptions.postcss is not a function
Syntax error: ...Unknown word //
```

All three show up on routes that import app/globals.css (every page) and
the cause is the same: the App Router RSC layer matches app/globals.css
against a webpack rule whose use[] only contains next-flight-css-loader,
which returns a checksum placeholder for HMR but webpack JS parser has to
read the raw CSS bytes first. The JS parser chokes on every CSS at-rule
token and on the colon from :root{}.

Survives Next.js 15.3, 15.4, 15.5. Reproducible with @tailwindcss/postcss
4.3.3 + tailwindcss 4.3.3 + default postcss.config.js form. The issue is
structural in Next's loader chain for app/ globals in dev mode -- no amount
of CSS content edits escape it.

## The fix that actually works

Add a webpack rule BEFORE Next's own CSS rules. The rule must process
every CSS import under src/app/ through css-loader + postcss-loader --
Next RSC layer will still wrap the output for HMR, but by then the file
is valid CSS-as-JS.

```js
// next.config.js
const path = require("path");
const postcss = require("postcss");
const tailwindcss = require("@tailwindcss/postcss");

const cssLoader = path.resolve(
  "./node_modules/next/dist/build/webpack/loaders/css-loader/src");
const postcssLoader = path.resolve(
  "./node_modules/next/dist/build/webpack/loaders/postcss-loader/src");

module.exports = {
  eslint: { ignoreDuringBuilds: true },
  output: "standalone",
  webpack(config) {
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
            // ponytail: postcss factory REQUIRED on css-loader too -- Next's
            // css-loader reads rawOptions.postcss() during init.
            postcss: () => ({
              postcss,
              postcssWithPlugins: postcss([tailwindcss()]),
            }),
          },
        },
        {
          loader: postcssLoader,
          options: {
            // ponytail: same factory shape; missing this gives
            // "options.postcss is not a function" at postcss-loader.
            postcss: () => ({
              postcss,
              postcssWithPlugins: postcss([tailwindcss()]),
            }),
          },
        },
      ],
    });
    return config;
  },
};
```

The postcss: () => ({...}) factory must be on BOTH loaders -- load-bearing
because Next's css-loader is forked and expects the same shape its internal
rule uses.

## After the fix

Restart dev server. http://localhost:3456/<route> returns 200. If you see
"Built-in CSS support is being disabled due to custom CSS configuration
being detected" -- that is a SUCCESS signal, not an error.

## Caveats

- The fix flattens globals.css to zero at-rules -- Tailwind @layer wrapper,
  @property register-hint blocks, and even the @import "tailwindcss"
  directive are processed by tailwindcss() instead of being shipped raw.
  Animations and media queries (@keyframes, @media) survive because
  postcss-loader passes them through.
- next/font requires its own loader wiring (it sets up font-face targets
  that also need css-loader); if you do not need it during dev, drop
  next/font/google from layout.tsx and rely on system fonts.
- Other pages that import globals.css expecting Tailwind utility classes
  (.btn-primary, .container-page) need those classes still defined in
  the new flattened globals.css.

## Stale .next server trap

After applying this fix, curl http://localhost:3456/<route> may STILL
return 500 from a cached compile. The error mentions files that do not
exist (globals.processed.css, styles-collector.tsx, next.config.ts) or
imports that were removed. Fix:

```
fuser -k 3456/tcp 2>/dev/null; sleep 3
rm -rf .next node_modules/.cache
npm run dev
```

The order matters: kill the port-holder FIRST, then nuke .next, then
start fresh. Leftover next-server PID holds modules in memory even after
.next is deleted.

## Toolchain

- bun install works; pnpm install hits interactive approve-builds prompts
  on the same lockfile -- pnpm refuses to install until at least one of
  unicode-animations, sharp, unrs-resolver is approved.
- Next 15.3, 15.4, 15.5 all reproduce the bug with the same fix recipe.
- Downgrade to Next 14 or replace @tailwindcss/postcss with tailwindcss@3
  are alternative escapes if this fix is unacceptable -- Next 14's chain
  has css-loader correctly wired for App Router globals.

## Verification

After applying, dev server should produce:

    Compiled /whyareyoulikethis in 1255ms (752 modules)
    GET /whyareyoulikethis 200 in 1436ms

If you get 200 in 32ms on subsequent requests, the page is in HMR cache
and rendering correctly.
