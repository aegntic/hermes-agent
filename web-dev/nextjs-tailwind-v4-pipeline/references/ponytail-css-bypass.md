# Ponytail CSS bypass pattern (2026-07 creative session)

When the user is in ponytail mode and the page is "blank" / 500 after any CSS/layout/theme change:

1. Kill + clean ritual (mandatory):
   pkill -f "next dev" || true
   lsof -ti:3456 | xargs -r kill -9 || true
   rm -rf .next

2. If still broken on restart, **bypass immediately**:
   - Rewrite the affected route (e.g. src/app/page.tsx or the hero component) to a self-contained export using only:
     - inline style={{ background: '#1f2229', color: '#f4f4f6' }}
     - plain Tailwind layout (max-w-*, mx-auto, px-*, grid, etc.)
     - No import of globals.css, no Shell, no CSS-dependent components
   - This matches the exact move that made the mid-grey plush theme visible in the session.

3. Only after the page renders the new content, circle back to the real pipeline fix (Option D scoped hook in next.config.js + remove the raw @import "tailwindcss" line if present).

4. Re-test with:
   curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3456/<route>
   curl -s http://localhost:3456/<route> | grep -oE 'the thing you just added'

This pattern was repeated >10 times in the session. The pipeline is secondary to "make the screen show the work".

Emergency sed (used multiple times):
sed -i '1d' src/app/globals.css

Never explain the full webpack theory while the page is invisible. Ship visible first.