# Cognitive Operator page integration

Live URL: https://aegntic.ai/cognitive-operator/  
Source: `public/cognitive-operator/index.html` (static SOHub narrative; not generator body)

## What it is vs Cos

| | Cognitive OS | Cognitive Operator |
|--|--------------|-------------------|
| Path | `/cognitive-os/` | `/cognitive-operator/` |
| Role | Policy + verification OS / living stack | Product thesis: sovereign operator runtime that persists and acts |
| Do not | Merge pages into one | Treat as orphan microsite |

## Integration checklist (when touching this URL)

1. **Chrome:** home-exact MENU (label then dots) + shared footer links — not nav-back only.
2. **Fonts:** Inter + Satoshi (no Space Grotesk).
3. **IA:** menu item “Operator”; footer; `content/projects.json` entry (`url: /cognitive-operator/`); `sitemap.xml` + `llms.txt` via `build-site.mjs` static list.
4. **Redirects:** `/cognitive-operator` → `/cognitive-operator/` 301 in `public/_redirects`.
5. **Related strip** on page: links to `/cognitive-os/` and aedex.ing.
6. **Home:** Cos section secondary CTA “Operator thesis” → `/cognitive-operator/`.
7. **projects.json:** include `body` or generator must tolerate missing body (`p.body || p.summary`).

## Assets

prompt.Fail ouroboros (transparent) above “Not magic…” section:

- `public/prompt-fail-ouroboros.png`
- Knockout helper: `scripts/knockout-prompt-fail.py`

## Generator pitfall

Adding a project without `body` crashed `build-site.mjs` and wiped generated public pages mid-session. Always guard optional fields before shipping generator edits.

## Branch

IA work ships on `feat/anti-dilution-aedex-focus` (or successor) until explicit merge approve.
