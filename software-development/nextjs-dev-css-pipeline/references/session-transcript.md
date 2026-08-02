# Session diagnostic traces — patterns to recognize

Five concrete failure profiles observed across multiple restarts on the same Next 15.4.6 / Tailwind v4 / bun project. Each shows what the dev server actually printed, what it looked like, and why the message is misleading.

---

## 1. `@import "tailwindcss"` line 1 col 0 — looks like Tailwind crash, almost always is

```
./src/app/globals.css
Module parse failed: Unexpected character '@' (1:0)
> @import "tailwindcss";
| 
| /* ─── Design Tokens ───
```

The error is webpack's JS parser failing on the CSS file. **Reading direction matters**: scroll the dev log for `Loaded in NNNms … Compiled /<route> in NNNms (NNN modules)` lines — if you see those immediately above the error, the dev actually compiled and rendered once, and what you are seeing is a STALE error replay from a previous compile cycle. Touching the file (or waiting for HMR) usually clears it. Or `rm -rf .next` and restart if you need the cleanest state.

---

## 2. `globals.processed.css` in trace, file does not exist

```
./src/app/globals.processed.css
Syntax error: ... Unknown word // (2:0)

  1 | // Imports
2 | import ___CSS_LOADER_API_IMPORT___ from "..."
```

`globals.processed.css` was a temporary file created by an earlier workaround and then deleted, BUT `.next/server/app/` still has compiled module references to it. **The file you deleted isn't the file webpack is compiling** — Next's persistent module cache holds onto deleted imports.

Fix:
```
fuser -k 3456/tcp 2>/dev/null
rm -rf .next node_modules/.cache
npm run dev
```

Same symptom after deleting any CSS file the layout tree once imported: any pre-rule injection of file `X` followed by deletion of `X` will produce this for several restarts until the cache catches up.

---

## 3. `next.config.ts` reload loop showing OLD errors

```
⚠ Found a change in next.config.ts. Restarting the server to apply the changes...
⨯ ./src/app/globals.css
Module parse failed ...
```

`next.config.ts` reload detects any FS change on a config file. But after a config swap (e.g. `.mjs` → `.js` → `.ts`), the watcher can keep referencing the old path. Symptom: the error message mentions files the current config doesn't reference.

Fix: ensure only ONE `next.config.{js,ts,mjs}` exists. After a swap, delete the old one explicitly. If the old version still appears in error traces, the watcher is cached — `rm -rf .next` and the next dev start picks up the lone remaining config.

---

## 4. Loader order flipped → `// Imports` unknown word

```
./src/app/globals.css:1:1
Syntax error: Unknown word //
> 1 | // Imports
2 | import ___CSS_LOADER_API_IMPORT___ from "...css-loader/runtime/api.js";
```

Webpack 5 runs `use: [...]` loaders **right-to-left**. If you wrote:

```js
use: [postcssLoader, cssLoader]  // ← postcss FIRST in array, but
                                  //    Webpack runs the LAST entry first
```

Then `css-loader` runs FIRST on the raw CSS, emits its JS bootstrap (which starts with `// Imports` because webpack's bundler uses `//` line comments). PostCSS sees the result and chokes on `//`.

**Always**: `use: [cssLoader, postcssLoader]`. The CSS-loader is on the LEFT (runs LAST), postcss-loader is on the RIGHT (runs FIRST). Intuitive-feeling reversed order in code, but matched to webpack's spec. See the SKILL.md section "Why `use: [cssLoader, postcssLoader]` not the reverse" for the rationale.

---

## 5. Server banner says wrong Next version

```
▲ Next.js 15.4.6  ← banner says 15.4.6
…
"next": "15.3.6",  ← package.json says 15.3.6
node_modules/next/package.json: "version": "15.3.6"  ← installed 15.3.6
```

The banner reports whatever's LOADED in memory, not what's on disk. When the dev process is left alive across package.json edits or partial reinstalls, the running node has the prior version. `bun install` rewrites lockfile + node_modules but does NOT kill the running dev.

Fix:
```
fuser -k 3456/tcp 2>/dev/null      # kill anyone on the port
sleep 3
rm -rf node_modules/.cache .next
npm run dev                        # fresh boot, fresh node version
```

---

## What "200 OK" actually means

`curl -sI http://localhost:3456/<route>` returning `HTTP/1.1 200 OK` after a Next dev restart is necessary but not sufficient. The page compiles + serves, but the HTML body is what matters. Quick check:

```
curl -s http://localhost:3456/<route> | grep -oE 'class="(doomscroll-hero|browser-window)"'
```

If your component classes appear in the markup, the CSS loader chain is wired correctly end-to-end. A 200 with empty body or _error pages means the route compiled but rendered an error boundary — usually a runtime error in a server component that's downstream of the CSS pipeline.

---

## MCP / file-search note

If you suspect a CSS file's content is being misread, check the disk file directly:
```
search_files pattern="^/\* ponytail:" path="<project>"
```

The marker comment pattern in the SKILL.md "ponytail marker convention" works as a search-time authenticity check — if the disk file has the marker, the live config matches; if not, the file is from an earlier session and the dev server is reading stale state.
