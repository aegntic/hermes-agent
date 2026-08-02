# Next.js 15.4 CSS rule dump — observed output

Output captured from `dump-rules.config.js` against a Next 15.4.6 + Tailwind v4 + App Router project where `app/globals.css` had `@import "tailwindcss"`. Trimmed to the rules that matter.

## Client bundle (RULE[13])

```
RULE[13][2] test=/home/.../node_modules/ sideEffects=false
  use[0]=loader.js                              # mini-css-extract-loader
  use[1]=index.js                               # css-loader
  use[2]=next-font-loader
RULE[13][3] test=/home/.../node_modules/ sideEffects=false   # next/font/local/target.css
  use[0]=loader.js  use[1]=index.js  use[2]=next-font-loader
RULE[13][4] test=/\.(css|scss|sass)$/ sideEffects=undefined   use=object  # catch-all (resolve-url)
RULE[13][5] test=/\.module\.css$/ sideEffects=true
  use[0]=next-flight-css-loader.js
  use[1]=loader.js                              # mini-css-extract-loader
  use[2]=index.js                               # css-loader
  use[3]=index.js                               # postcss-loader
RULE[13][6] test=/\.module\.css$/ sideEffects=true
  use[0]=next-style-loader  use[1]=index.js  use[2]=index.js
RULE[13][10] test=/(?<!\.module)\.css$/ sideEffects=true
  use[0]=next-flight-css-loader.js
  use[1]=loader.js
  use[2]=index.js
  use[3]=index.js
RULE[13][12] test=/(?<!\.module)\.css$/ sideEffects=true
  use[0]=next-style-loader  use[1]=index.js  use[2]=index.js
```

`RULE[13][10]` is the App Router global CSS rule on the client. Chain is correct: flight + mini-css-extract + css-loader + postcss-loader.

## Server bundle (RULE[18])

```
RULE[18][2] test=/home/.../node_modules/ sideEffects=false use=object
RULE[18][4] test=/\.(css|scss|sass)$/ sideEffects=undefined  use=object
RULE[18][5] test=/\.module\.css$/ sideEffects=true
  use[0]=next-flight-css-loader.js
  use[1]=index.js
  use[2]=index.js
RULE[18][10] test=/(?<!\.module)\.css$/ sideEffects=true
  use[0]=next-flight-css-loader.js     <-- only this one
```

`RULE[18][10]` is the same rule but on the server side. It contains ONLY `next-flight-css-loader.js`. No mini-css-extract, no css-loader, no postcss-loader. Webpack parses the raw CSS bytes as JS and fails on the first `@`.

## The break

The App Router layout (`app/layout.tsx`) imports `app/globals.css`. The webpack module graph forms:

- `app/layout.tsx` -> `app/globals.css` -> resolves through `RULE[18][10]` because the issuer (`app/layout.tsx`) matches `APP_LAYER_RULE` = `{ or: [reactServerComponents, serverSideRendering, appPagesBrowser] }`. The server compile attempts to parse CSS as a JS module.
- `next-flight-css-loader` returns a placeholder JS string by design (HMR checksum for non-modular imports). It does NOT transform CSS. Webpack then sees the raw CSS bytes as a JS module and crashes on `@`.

## Implications

- The fix is to keep `globals.css` out of the server RSC chain entirely. See `SKILL.md` Option A.
- Tailwind v4 docs recommend `@import "tailwindcss"` in `globals.css`. They are not wrong — Next 15.3 and earlier handled this fine. The regression is specific to 15.4.x dev-mode CSS pipeline.
- Confirm a regression versus local-only by checking `node_modules/next/dist/build/webpack/config/blocks/css/index.js` — the App Router global CSS rule that does NOT include `css-loader` in `use[]` is the smoking gun.
