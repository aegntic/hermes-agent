# Social Skills — proven rebuild recipe (Post Bridge → Social Skills)

Reference implementation for `reference-site-rebuild`. Post Bridge (indie cross-poster, DaisyUI emerald) was probed and rebuilt as **Social Skills**, a working multi-platform composer with an SEO compare hub. Rebranded mid-session from Postlane.

## Stack
Next.js App Router + Tailwind + route handlers + `data/db.json` + cookie session (`socialskills_session`, httpOnly, `sameSite:lax`, `maxAge 30d`). `bun run dev -p 3456` / `bun run start -p 3456`.

## Core feature (cross-poster) that genuinely works
- Store seeded with **10 connected accounts** (one per platform) so the desk is never empty.
- `/api/posts` runs a **local publisher** per account that enforces real rules and returns independent results:
  - Instagram / TikTok / Pinterest → fail without media
  - YouTube → fail without video; Google Business → fail with video
  - X / Twitter → strip `https://`, `www.`, and bare `domain.tld` links from caption (regex, then collapse whitespace)
  - caption length limit per platform
  - success → `url` like `https://x.com/{user}/status/{slug}`; failure → `{success:false, error}`
- Result is `post.status: posted|partial|failed` per aggregate + per-account `results[]`. UI shows a **Latest run** panel, not a fake success toast.
- `/api/caption` improves text: real OpenAI-compatible call when `OPENAI_API_KEY` / `XAI_API_KEY` / `OPENROUTER_API_KEY` set (model `gpt-4o-mini` / `grok-2-latest`), deterministic local rewriter otherwise. Source tagged `model` vs `local`.

## Rebrand mid-session (Postlane → Social Skills)
Bulk `perl -pi -e` over `*.ts/tsx/md/json/css`, then fix the breakage:
- identifier `vsSocial Skills` → `vsSocialSkills`
- logo glyph `P` → `Ss`
- `socialskills.app` URL
- **Always re-run `bun run build` after a bulk rename** — a stale server on the same port served 404s for new routes (e.g. `/journey`) until the old PID was killed (`pkill`/kill by PID owning port 3456).

## SEO compare set
Hub `/compare` + 8 competitor slugs (post-bridge, postiz, buffer, publer, later, hootsuite, typefully, socialbee) + original-brand page. Each: title/H1 `{App} vs {Competitor}: features, pricing and which is better in 2026`, FAQPage + BreadcrumbList + Product JSON-LD, side-by-side table, honest verdict, CTA, internal links. `sitemap.xml` + `robots.txt` list compare URLs.

## Bonus: gbrain memory → web (`/journey`)
`/api/journey` shells out to the Hermes graph builder:
```
PYTHONPATH=/home/ae/.hermes/hermes-agent HERMES_HOME=/home/ae/.hermes \
  python3 -c "from agent.learning_graph import build_learning_graph; print(json.dumps(build_learning_graph()))"
```
Returns 139 nodes / 100 edges / 22 memory cards. Page renders an SVG timeline + cluster bars.
**Why:** the gbrain MCP was parked (Connection closed), but the builder reads the **same memory store** directly — so this bypasses the broken MCP. Use whenever journey/memory data is needed in an app and the MCP is down.

## CE Hermes-native tooling install gotchas (`ce-setup`)
- `vhs`: `GOROOT=/usr/lib/go` before `go install github.com/charmbracelet/vhs@latest`.
- `silicon`: cargo link fails on missing `libxcb-shape.so` / `libxcb-xfixes.so` → `sudo apt-get install libxcb-shape0-dev libxcb-xfixes0-dev`, then `cargo install silicon`.
- `ast-grep` agent skill: `npx skills add ast-grep/agent-skill -g -y` errors "PromptScript does not support global install" but still lands in `~/.hermes/skills/ast-grep` — verify with `ls`, not the exit code.
- `ce` dispatcher at `~/.local/bin/ce` maps `ce setup` etc. to the Hermes skill runner (routes around Claude-Code `/ce-*` commands).

## Checks shipped
- `scripts/check-platforms.mjs` asserts the X link-strip regex.
- `/api/journey` assertion: nodes>0, source=`gbrain-memory`, memory kind present.
