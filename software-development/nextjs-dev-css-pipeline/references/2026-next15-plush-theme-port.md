# 2026 Next 15 + dark plush theme port session notes

Context: long debugging of `@import "tailwindcss"` parse failures in Next 15.3/15.4 dev (flight-css-loader only chain). Project also requested mid-grey (`#1f2229`) Pixar-plush 3D visual language (Wu-Tang `#f0d65a` + azure neon `#4a9eff`) + Postbridge-style landing layout on the main page while the CSS pipeline was broken.

## Key durable patterns observed
- Stale process + log replay was extreme. User pasted old dev output; agent had to always do live `curl + grep for rendered classes` + `ss -tlnp | grep 3456` + explicit `kill -9` before trusting state.
- When pipeline hostile, ponytail escape hatch = pure inline-style self-contained `page.tsx` (or route) using only `style={{background: '#1f2229', color:'#f4f4f6'}}`. Delivers the full requested visual + layout port (hero mock + sections + stats + testimonials) without depending on globals.css.
- Recovery ritual that worked repeatedly: `pkill -f "next dev"`, `lsof -ti:3456 | xargs kill -9`, `fuser -k`, `rm -rf .next node_modules/.cache`, fresh `npm run dev`, then immediate curl + content grep.
- Version banner lies; lockfile changes (bun/pnpm) do not kill the old node process.
- Loader order must be `[cssLoader, postcssLoader]` (right-to-left). Flipping produces the `// Imports` / "Unknown word //" error.
- Both loaders need the `postcss: () => ({ postcss, postcssWithPlugins })` factory.

## Ponytail application
- Used `write_file` for the minimal inline dark page to unblock visual delivery.
- Shortest diff + code first.
- When the user needed the full reference layout under the new theme, the inline approach satisfied the request without waiting for the CSS war to end.

This session reinforced that the "live verification + inline fallback + explicit port kill + rm -rf .next" is the practical ritual for this class of Next 15 Tailwind v4 fights.