# PostCSS Loader Option Shape

The Next-bundled `postcss-loader` and `css-loader` accept a `postcss` option that must be a **function** returning an object with this exact shape:

```js
options.postcss = () => ({
  postcss,                       // the postcss instance (require('postcss'))
  postcssWithPlugins,            // postcss([plugin1(), plugin2(), ...])
});
```

## Common failures

| Error | Cause | Fix |
|-------|-------|-----|
| `Cannot read properties of undefined (reading 'process')` (from postcss-loader) | `options.postcss` was not provided | Add the factory |
| `TypeError: ... is not a function` (from postcss-loader) | Provided a `postcss` value that isn't a function factory (e.g. you passed `postcss: postcss` directly) | Use `postcss: () => ({...})` factory form |
| `rawOptions.postcss is not a function` (from css-loader) | css-loader requires the same factory on its own options; adding it to postcss-loader only fixes half | Add factory to BOTH loaders' options |

## Source-level confirmation

From `node_modules/next/dist/build/webpack/loaders/postcss-loader/src/index.js`:

```js
const { postcssWithPlugins } = await options.postcss();
```

From `node_modules/next/dist/build/webpack/loaders/css-loader/src/index.js`:

```js
const { postcss } = await rawOptions.postcss();
```

Note: postcss-loader uses `postcssWithPlugins` (already-initialised processor), css-loader uses `postcss` (the raw instance). Both are used internally — get them both right.

## The complete factory pattern (works)

```js
const postcss = require("postcss");
const tailwindcss = require("@tailwindcss/postcss");

const factory = () => ({
  postcss,
  postcssWithPlugins: postcss([tailwindcss()]),
});
```

## Why the factory form?

Next caches loader option metadata at config setup time. If `options.postcss` is a plain object, Next tries to invoke it and fails. Wrapping in `() => ({...})` defers the postcss instance lookup until loader invocation, and allows Next to manage the postcss lifecycle correctly across builds.
