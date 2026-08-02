# Loader order: why `[css-loader, postcss-loader]` works and `[postcss-loader, css-loader]` doesn't

## webpack 5 loader execution order

`use: [loaderA, loaderB]` runs **right-to-left** in webpack 5. The first
loader in the array runs LAST on the source. The last loader in the array
runs FIRST.

If you write a webpack chain that you read in source order as
"raw → A → B → JS", that's wrong. Actual order is `raw → B → A → JS`.

This bit me in `next.config.js` — I wrote `[postcss-loader, css-loader]`
because I was reading left-to-right. The error that surfaced:

```
Syntax error: globals.css Unknown word //
> 1 | // Imports
   2 | import ___CSS_LOADER_API_IMPORT___ from "...css-loader.../api.js";
   3 | var ___CSS_LOADER_EXPORT___ = ___CSS_LOADER_API_IMPORT___(true);
```

That `// Imports` line is the JS preamble css-loader injects at the top of
every CSS module's transformed output. With my array order, webpack ran
css-loader first (raw CSS → JS module with `// Imports` preamble), then
postcss-loader received the JS-form output. PostCSS 8 only knows `/* */`
comments — `//` is invalid in CSS — so it died.

The correct order for "PostCSS processes CSS, then css-loader turns it
into a JS module" is:

```js
use: [
  cssLoader,      // runs LAST  — consumes processed CSS, emits JS module
  postcssLoader,  // runs FIRST — consumes raw CSS, emits processed CSS
]
```

## Quick check before submitting a new loader chain

```js
config.module.rules.forEach((rule, i) => {
  if (!rule.oneOf) return;
  rule.oneOf.forEach((sub, j) => {
    const uses = Array.isArray(sub.use) ? sub.use : [];
    console.log(`R[${i}][${j}] (right-to-left execution):`);
    uses.slice().reverse().forEach((u, k) => {
      const name = u && u.loader
        ? u.loader.split("/").pop()
        : "<fn>";
      console.log(`  step ${k + 1}: ${name}`);
    });
  });
});
```

If a loader is producing wrong output, check this log to see which loader
saw the raw file first.
