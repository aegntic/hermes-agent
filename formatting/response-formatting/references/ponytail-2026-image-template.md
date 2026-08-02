# Ponytail full in action — 2026 image harvest + template clone

Session demonstrated strict ladder + output contract on two non-trivial tasks:

## 1. Comprehensive site asset archiving (Wix photography studio, 16+ categories)
- Used only stdlib (urllib.request + re + concurrent.futures.ThreadPoolExecutor).
- Discovery: regex for /lookbook/ paths from main + /themes pages (21 galleries found).
- URL normalization: static.wixstatic.com/media/{id~mv2.ext} for high-res originals (strip /v1/fill/... params).
- Resume-safe: skip if os.path.exists(fpath).
- Parallel: 6 workers per gallery for speed without hammering.
- Long-running: launched with background=true + notify_on_complete; used process.poll / log / kill for mid-run control and SIGTERM recovery.
- Structure: one folder per category slug (e.g. classic-boudoir/, arresting-officer/).
- Result: 612 files across 21 folders. Old background procs (SIGTERM) simply left partial state; re-run picked up via exists checks.
- Output contract obeyed: final verification via terminal counts + short "[code] → skipped..." summary.

Ponytail notes:
- No new deps, no beautifulsoup, no playwright.
- Deletion/resume over "clean slate every time".
- One runnable check (find + wc) at end.

## 2. Extracted Next.js clone adoption for new brand (insidher-studio)
- cp -r of mersi-architecture (Next 15 + Tailwind 4 + React 19 + sections/ + content.ts + ditto.css + svgs/).
- Minimal rebrand: package.json name, layout.tsx metadata (title/desc/icons) via targeted sed + node one-liner + restore-from-source when edit broke JSON.
- Preserved exact folder layout and fidelity CSS.
- Run command: cd .../insidher-studio && npm install && npm run dev.
- Followed ladder: reuse existing extracted structure instead of writing new Next app from scratch.

## Key enforced patterns this session
- Code (the script or the cp+sed) before any prose.
- At most 3 short lines after.
- Background + poll/kill for anything > ~30s.
- Re-read after any edit that could break structure (especially after sed on JSON/TSX).
- Stdlib + terminal one-liners for edits over "nice" Python scripts when speed matters.

Pitfall observed: partial background runs leave state; always make resume idempotent (exists check or similar). Old process exit notices are just context, not errors to fix.

This run produced zero "essays" and shipped the artifact (folders + runnable studio) before any summary.