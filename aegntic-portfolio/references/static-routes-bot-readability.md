# Static routes + bot readability (aegntic.ai)

## Live route map (canonical)

| Path | Source |
|------|--------|
| `/` | root `index.html` |
| `/blog/` | `public/blog/index.html` |
| `/blog/<slug>/` | generated from `public/content/blog/<slug>.md` |
| `/research/` | generated index → links into `/blog/<slug>/` |
| `/projects/` | generated from `content/projects.json` |
| `/projects/<slug>/` | one page per project |
| `/audits/` | generated offer page |
| `/about/` | generated short about |
| `/cognitive-os/` | `public/cognitive-os/index.html` (full Cos page) |
| `/robots.txt` `/sitemap.xml` `/llms.txt` `/site.css` | `public/` |

Canonical article URL is **`/blog/<slug>/`** (research index is a directory, not a second copy of posts).

Cognitive OS project card: `/projects/cognitive-os/` → CTA to `/cognitive-os/`.

## Generator contract

- Script: `scripts/build-site.mjs`
- MD engine: system `pandoc` (`-f markdown -t html5`)
- If pandoc missing and `public/blog/index.html` exists → exit 0 (reuse committed pages for CF)
- Outputs also rewrite `public/sitemap.xml` + `public/llms.txt` + `public/robots.txt`

## SPA catch-all anti-pattern

Broken (was production):

```
/*    /index.html   200
```

Symptom after deploy: `curl https://aegntic.ai/blog/` returns home title `Mattae Cooper (@aegntic)…`.

## CF `.html` ↔ bare-path loop

Broken pair:

```
# our _redirects
/cognitive-os  /cognitive-os.html  301
# CF also 308s .html → extensionless
/cognitive-os.html  →  /cognitive-os
```

curl -L oscillates forever. **Never** redirect bare ↔ `.html` both directions.

Safe pattern — directory index:

```
public/cognitive-os/index.html   →  https://aegntic.ai/cognitive-os/
```

Safe `_redirects` (in `public/_redirects`):

```
/home    /   301
/home/   /   301
/cognitive-os.html  /cognitive-os/  301
/cognitive-os-raw.html  /cognitive-os/  301
```

## Contact API

- UI: home `#ctaOpen` / `#floatingCta` toggle `#contactFormPanel`
- `POST /api/contact` JSON `{ name, email, subject, message }`
- Function: `functions/api/contact.ts` → D1 `messages` (migration `migrations/0002_create_messages.sql`)
- Honeypot field `company` discarded client-side
- Fallback copy points at `hello@aegntic.com`

## Post-deploy probe

```bash
for u in /blog/ /research/ /projects/ /audits/ /cognitive-os/ /sitemap.xml /llms.txt; do
  echo -n "$u "
  curl -sL --max-redirs 3 "https://aegntic.ai$u" | grep -oE '<title>[^<]+|urlset|^# aegntic' | head -1
done
# fail if any path still has home Person title or redirect loop (curl exit 47)
```

Expect distinct titles / xml / markdown — not the home Person title on every path.

## Home link surface

Menu + footer must include `/projects/` `/research/` `/blog/` `/audits/`. Work cards point at `/projects/<slug>/` (detail holds external live URL). Work with me opens contact dropdown, not mailto-only.

## Design tokens (subpages)

Match home light theme in `public/site.css`:

- `--bg #f0f6f8` · `--text-dark #0c1016` · `--accent #00b39f` · Inter
