// ponytail: Option A workaround for Next 15.4 + Tailwind v4 globals.css pipeline.
// Drop this file at `src/app/styles-collector.tsx` and import + render it from
// `src/app/layout.tsx`. The `"use client"` directive forces the CSS import to
// only enter the webpack client bundle, which has the full css-loader +
// postcss-loader chain (the server RSC layer's stripped chain is the bug).
//
// Usage:
//   1. Drop this file into `src/app/styles-collector.tsx` (adjust the relative
//      CSS path if your tree differs).
//   2. In `src/app/layout.tsx`:
//        import { StylesCollector } from "./styles-collector";
//        // ...remove any top-level `import "./globals.css"`...
//        return (
//          <html ...>
//            <body ...>
//              <StylesCollector />
//              {children}
//            </body>
//          </html>
//        );
//   3. Delete `.next` and restart `npm run dev`.
//   4. **Drop `next/font` (Geist/Fraunces/Newsreader) imports from `layout.tsx`.**
//      Leaving them while also using `<StylesCollector />` triggers a server-side
//      postcss-loader crash (`Cannot read properties of undefined (reading 'process')`)
//      because next/font's Google Fonts loader walks the layout's module graph and
//      hits the client boundary created by `StylesCollector`. If you must keep
//      next/font, see SKILL.md "Critical pairing" note on Option A.

"use client";

import "./globals.css";

export function StylesCollector() {
  // ponytail: zero-render client component. It exists only to pull globals.css
  // through the client compiler where the loader chain (css-loader + postcss-loader)
  // actually runs. Without "use client" this would land in the RSC layer and
  // re-trigger the module-parse error described in the parent skill.
  return null;
}
