---
name: nextjs-dev-css-pipeline
description: Fix Next 15 App Router CSS crash from flight-css-loader
---

# Next.js 15 App Router dev CSS pipeline debugging

## When to load

CSS files imported from `app/` (App Router) crash in `next dev` with one of:

- `Module parse failed: Unexpected character '@'` / `Unexpected token` pointing at `@import`, `@layer`, `@property`, `@keyframes`, or `@supports`
- `Module build failed: TypeError: options.postcss is not a function`
- Loading the dev server shows the rule chain only containing `next-flight-css-loader` for app/ CSS files
- Tailwind v4 `@tailwindcss/postcss` works in some pages but breaks in others

## The diagnosis checklist

Run these in order. Each fails before the next.

1. Identify the loader chain. Add a webpack hook to dump rule.oneOf entries that touch CSS:

   ```js
   webpack(config) {
     config.module.rules.forEach((rule, i) => {
       if (!rule.oneOf) return;
       rule.oneOf.forEach((sub, j) => {
         const testStr = sub.test && sub.test.toString();
         if (!testStr || (!testStr.includes('css') && !testStr.includes('sass'))) return;
         const uses = Array.isArray(sub.use) ? sub.use.map((u, k) => {
           const ll = u?.loader ? String(u.loader).split('/').pop() : typeof u;
           return `use[${k}]=${ll}`;
         }).join(' ') : `use=${typeof sub.use}`;
         console.log(`R[${i}][${j}] test=${testStr.substring(0, 60)} layer=${JSON.stringify(sub.issuerLayer || '')} ${uses}`);
       });
     });
     return config;
   }
   ```

   The server bundle (rule index around R[18]) on Next 15.x typically shows ONLY `use[0]=next-flight-css-loader.js` for app/ global CSS — that is the broken state. No css-loader. No postcss-loader.

2. Confirm the file content. `head -3 src/app/globals.css` against the error trace. If the trace shows `@import "tailwindcss"` but the file is plain CSS, your .next cache is stale — see Recovery section below.

3. Confirm `next.config.{js,ts}` shape. CommonJS `.js` form is the safest. `.ts` form triggers a transpile step that can mask or duplicate the webpack hook.

## The fix

Pre-pend a high-priority webpack rule for `src/app/**/*.css` files. Both loaders need `options.postcss: () => ({ postcss, postcssWithPlugins })`.

```js
// next.config.js
const path = require("path");
const postcss = require("postcss");
const tailwindcss = require("@tailwindcss/postcss");

const cssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/css-loader/src");
const postcssLoader = path.resolve("./node_modules/next/dist/build/webpack/loaders/postcss-loader/src");

const nextConfig = {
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
              postcss,
              postcssWithPlugins: postcss([tailwindcss()]),
            }),
          },
        },
        {
          loader: postcssLoader,
          options: {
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

module.exports = nextConfig;
```

When the rule fires, Next prints `Warning: Built-in CSS support is being disabled due to custom CSS configuration being detected.` — that is the success signal, not a failure.

## Why postcss-loader needs `options.postcss: () => ({...})`

Next's `next/dist/build/webpack/loaders/postcss-loader/src/index.js` line ~52 does `await options.postcss()`. Passing `options.postcss` as a plain object throws `TypeError: options.postcss is not a function`. The factory form `() => ({ postcss, postcssWithPlugins })` is the only form that survives the build.

## Why both loaders need the option (not just one)

`css-loader/src/index.js` also does `await rawOptions.postcss()` for its own internal plugins derivation. So even though the actual `postcssWithPlugins` runs in `postcss-loader`, css-loader imports the same factory. Provide it on both.

## Why `use: [cssLoader, postcssLoader]` not the reverse

Webpack 5 runs loaders **right-to-left**: the LAST entry in the `use` array runs FIRST. So `use: [cssLoader, postcssLoader]` means:

- `postcssLoader` (right) runs first → processes raw CSS through Tailwind v4 → emits flat CSS
- `cssLoader` (left) runs second → consumes the postcss output → emits the JS module

If you flip it to `use: [postcssLoader, cssLoader]`, `css-loader` runs first and converts CSS to JS (which adds `// Imports` shim comments that webpack/JS parsers accept but PostCSS chokes on). Symptom: `Syntax error: globals.css Unknown word //` at line 1 of the css-loader output, plus `>` 1 | // Imports` in the trace. The fix is always to put postcss-loader **after** css-loader in the array, regardless of how natural LTR order feels.

## Recovery from stale .next cache

`.next/server/app/<route>` keeps compiled import graphs that reference deleted files. Symptom: error trace points at `./src/app/globals.processed.css` even though that file no longer exists and `layout.tsx` imports `./globals.css`.

Fix sequence:

1. `fuser -k 3456/tcp 2>/dev/null`
2. `rm -rf .next node_modules/.cache`
3. `npm run dev`
4. Verify with `curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3456/<route>`

If port 3456 still says `EADDRINUSE` after `fuser -k`, find the lingering listener: `ss -tlnp | grep 3456` then `kill -9 <pid>`.

## Tailwind v4 fallback (when the webpack hook path is hostile)

If postcss-loader invariants keep shifting or `@tailwindcss/postcss` breaks under Next's loader chain, drop Tailwind entirely for the branch:

1. Replace `src/app/globals.css` with plain CSS — no `@import`, no `@theme`, no `@property`. Define every variable you need inside `:root {}`.
2. Drop `@tailwindcss/postcss` from devDependencies and remove `postcss.config.*`.
3. Create utilities by hand. `.doomscroll-hero`, `.browser-window`, `.feed` etc. become plain rules.
4. Use NO `@-rules`. If you need `@keyframes` or `@media`, flatten into JS-applied styles or hardcode per breakpoint.

This trades style-system richness for a working dev server. Good escape hatch for a single-feature branch that needs to ship.

## Layout safety net

`next/font/google` triggers `postcss-loader` indirectly through `next-font-loader`. Two options:

- Drop `next/font/google` imports from layout. Use system fonts. Class names like `--font-geist-*` resolve to undefined in CSS but the page renders.
- Or accept that the next/font chain needs its own loader injection (Next handles this when built-in CSS is not disabled).

## ponytail marker convention

When you patch this in a project, comment at top of `next.config.js`:

```js
// ponytail: Next 15.x does not chain css-loader for app/ CSS. We prepend one.
```

And at top of the patched `globals.css`:

```css
/* ponytail: this branch drops Tailwind v4. Reason: ... */
```

Makes the intent visible in git history without extra docs.

## Reference

See `references/session-transcript.md` for the full session transcript showing the diagnostic trace, the false-start paths (downgrade Next, postcss.config.js variants, pre-baked compiled CSS, "use client" CSS imports, repeated regex-stripping of at-rules), and how each looked in the dev output before the real fix landed.

## Known false alarms

- `Module build failed: TypeError: rawOptions.postcss is not a function` — missing `options.postcss: () => ({...})` on css-loader. Add it.
- `Module parse failed at line N unexpected character '@'` on a .css file the server cannot parse — webpack hit `next-flight-css-loader` with empty CSS pipeline. Apply the fix above.
- `Built-in CSS support is being disabled` warning — fires when your custom rule takes over. Ignore.
- `Found a change in next.config.js. Restarting...` — Next reloading config; expected.
- Logs showing deleted files like `globals.processed.css` — `.next` cache is stale; see Recovery.
- Server banner says `Next.js 15.4.6` but `package.json` says `15.3.6` — a previous dev process is still running on port 3456. `ss -tlnp | grep 3456` shows the lingering pid.
- `next.config.ts` reload loop — Next sometimes reloads after edits and shows the OLD error from a deleted-then-re-created config file. `rm -rf .next` and restart.

## Live state vs pasted logs (critical in long sessions)

System messages frequently replay output from dead dev processes. The pasted error is often 5–20 minutes old.

Always verify the **running** server before believing any log:

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3456/<route>
curl -s http://localhost:3456/<route> | grep -oE 'class="[^"]*(hero|window|feed|mock)"' | head -3
ss -tlnp | grep 3456   # real listener, not fuser
```

Only after 200 + the classes you just shipped appear in the body, the pipeline is healthy.

## Ponytail escape hatch (inline dark plush when pipeline is toxic)

When the css-loader war blocks progress and the user needs the visual (mid-grey `#1f2229`, Wu-Tang `#f0d65a`, azure `#4a9eff`, reference layout), ship a self-contained inline-style page:

- `src/app/page.tsx` (or route) uses only `style={{background:'#1f2229', color:'#f4f4f6'}}` + minimal Tailwind.
- No dependency on globals.css for theme or layout.
- This lets you deliver the Postbridge-mimic hero + mock + sections while you continue debugging the loader chain.

Mark it:
```js
// ponytail: inline dark plush fallback; CSS pipeline still hostile
```

Re-introduce the @import + custom next.config rule only after the page renders the requested dark plush content.

## Recovery ritual (battle-tested order)

```bash
pkill -f "next dev" 2>/dev/null || true
lsof -ti:3456 | xargs -r kill -9 2>/dev/null || true
sleep 2
fuser -k 3456/tcp 2>/dev/null || true
rm -rf .next node_modules/.cache
npm run dev
```

Then immediately run the live checks above. Do not trust the first "Ready" line.
