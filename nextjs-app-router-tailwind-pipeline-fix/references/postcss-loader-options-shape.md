# Why both css-loader and postcss-loader need the `postcss` factory option

## The shape Next's postcss-loader expects

Next ships a custom `postcss-loader` (vendored at
`next/dist/build/webpack/loaders/postcss-loader/src/index.js`). It does
NOT use the upstream `postcss-loader` defaults. Inspect its
`pitch`/`normal` loader functions and you'll see:

```js
const { postcssWithPlugins } = await options.postcss();
//   ^^^^^^^^^^^^^^^^^^^^^ this is the runtime postcss instance
//                          ALREADY wired with all the configured plugins
let result = await postcssWithPlugins.process(root || content, processOptions);
```

The `options.postcss` field on the loader config is a factory function
that returns a promise resolving to `{ postcss, postcssWithPlugins }`.
`postcss` is the raw postcss library reference; `postcssWithPlugins` is
`postcss([...plugins])` — a postcss processor with the Tailwind v4
plugin (or any other plugins from your postcss config) already applied.

## Why css-loader needs the same option

css-loader has its own postcss integration for `@media` / `supports`
inlining and autoprefixer. It reads `options.postcss` the same way
(via `rawOptions.postcss()`). If you only set `postcss` on
`postcss-loader`, css-loader's own internal postcss stage will throw
`TypeError: rawOptions.postcss is not a function`.

## The fix: define the factory once, pass it to both

```js
const postcssOptions = () => ({
  postcss: require("postcss"),
  postcssWithPlugins: require("postcss")([
    require("@tailwindcss/postcss")(),
  ]),
});

// In your webpack rule's use[]:
use: [
  { loader: cssLoader, options: { ..., postcss: postcssOptions } },
  { loader: postcssLoader, options: { postcss: postcssOptions } },
]
```

Define `postcssOptions` as a function (not a frozen object) so each
loader invocation gets a fresh postcss instance. If you cache the
result and share it, both loaders mutate the same processor and
you'll see subtle ordering bugs.
