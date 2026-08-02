# Next.js 15 App Router Loader Chain — Observed Structure

Captured from a live `next.config.js` webpack hook dump on Next 15.3.6 / 15.4.6 with Tailwind v4 + App Router.

## The two-pass dump

The dump script prints once per webpack config that's built (client and server). Some rules show `use=object` on the first pass and resolve to a real array on the second pass because the underlying value is a getter-spread like `[..., getGlobalCssLoader(...)]`.

On the **first compile**, you typically see:

```
R[13][10] test=/(?<!\.module)\.css$/,/(?<!\.module)\.(scss|sass)$ layer={"or":["rsc","ssr","app-pages-browser"]} use=object
R[13][11] test=/(?<!\.module)\.css$/,/(?<!\.module)\.(scss|sass)$ layer= use=string
```

`use=object` means the value is a `use[]` array on a wrapped config object that doesn't expose `.use` directly. `use=string` means a single string-style loader. On the **second compile** after the page is requested:

```
R[13][10] test=/(?<!\.module)\.css$/ layer={"or":["rsc","ssr","app-pages-browser"]} use[0]=next-flight-css-loader.js use[1]=loader.js use[2]=index.js use[3]=index.js
R[13][11] test=/(?<!\.module)\.(scss|sass)$/ layer={"or":["rsc","ssr","app-pages-browser"]} use[0]=next-flight-css-loader.js use[1]=loader.js use[2]=index.js use[3]=index.js use[4]=index.js use[5]=cjs.js
```

This is the FULL chain on the **client** side: `next-flight-css-loader`, mini-css-extract `loader.js`, css-loader `index.js`, postcss-loader `index.js`. Plus the SCSS rule has sass-loader `index.js` and cjs-loader `cjs.js` for `@import` resolution.

## The RSC catch-all R[18]

On the server (RSC) compile, the rule sits next to `R[13]` but typically has fewer loaders. In the broken App Router + Tailwind v4 case, the server rule's `use=object` resolves to **`[next-flight-css-loader]`** — only one loader. css-loader / postcss-loader never fire.

This is the bug. The server-side RSC compile path treats the stylesheet as a hash placeholder (`export default JSON.stringify(checksum)`), so webpack never invokes css/postcss. But `next-flight-css-loader`'s body is `function(content) { return ... }` — it returns a valid JS string for the production build but in dev mode webpack appears to early-return raw content for HMR hashing, which leaves the CSS bytes unprocessed and the parser fails on the first non-JS character.

## What `getGlobalCssLoader` returns

For `isClient: true`, three loaders: `[client-style-loader, css-loader, postcss-loader]`.
For `isClient: false`, two loaders: `[css-loader, postcss-loader]`.

In Next 15.4 with default config, **both branches return this correctly** but the RSC layer's `next-flight-css-loader` blocks propagation because it's `markRemovable` and the chain hits a `use=object` spread that webpack may render to an empty array in dev for App-Router-targeted rules.

## The break condition

The chain breaks when the CSS file contains ANY token webpack's JS parser can't handle:
- `@import "tailwindcss"` — `@` is reserved JS
- `@theme`, `@layer`, `@property`, `@supports` — Tailwind v4 emits these after compilation
- `:root {` — `:` is JS only in label positions
- `// ` comments — invalid CSS syntax (we saw this exact bug after writing JS-style comments)
- `/*! banner */` — sometimes inline comments trip the parser

## The working fix: scope + unshift

```js
config.module.rules.unshift({
  test: /\.css$/,
  include: [path.resolve("./src/app")],
  use: [
    { loader: cssLoader, options: { ..., postcss: factory } },
    { loader: postcssLoader, options: { postcss: factory } },
  ],
});
```

This pushes a new rule above the existing RSC catch-all. Next detects the rule and disables its built-in CSS handling with the warning:

> Warning: Built-in CSS support is being disabled due to custom CSS configuration being detected.

**That warning is the success indicator.** If you see it, your rule won the priority battle and webpack will route every `.css` file under `src/app/` through css-loader + postcss-loader before RSC's `next-flight-css-loader` can mangle it.

## Crucial: factory must be on BOTH loaders

`postcss-loader` and Next-bundled `css-loader` separately require `options.postcss: () => ({ postcss, postcssWithPlugins })`. Add it to one and the other throws `options.postcss is not a function`. The factory must return the **same postcss instance** each call (or at least cache it) — re-instantiating throws because `@tailwindcss/postcss` has internal compile cache that breaks with multiple instances.
