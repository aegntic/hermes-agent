# Studio showcase (collection product on blank DNA)

Folder: `aesthetic-blanks/studio/` · Not a parts blank.

## Purpose

Multi-page site that **sells / demos** the aesthetic-blanks collection:

| Surface | Behavior |
|---------|----------|
| `/` | Catalog in the **visual language of a chosen blank** (e.g. Aki letter-matrix + works slider) |
| `/blank/[slug]` | Multi-page shell per blank; contenteditable live edit → localStorage |
| `/pricing` | Export unlock ($$); demo localStorage flag; Stripe later |

## When to rebuild studio

User says any of:

- "grids based website for aesthetic-blanks … live edit … export $$"
- "add [url] then USE it for the site showcasing the collection"
- "demo the advantages"
- "show me live preview" (after studio exists — start dev, screenshot)

Pipeline: **blank first (pass-2 if nuances), then studio DNA pass in the same session.** Shipping only the blank fails the second half.

## DNA transfer checklist

Copy layout intent from the source blank, not its product copy:

- [ ] Nav rhythm (e.g. mark-center ※)
- [ ] Hero treatment at **measured** scale (letter grid ~43px Tobias class, not invented mega type)
- [ ] Content rhythm (paired cards / **slider** if blank has dots, rails, tinted band)
- [ ] Footer block (black talk / collab)
- [ ] Token map from blank pass-2 (paper/ink/sky `#72a1c8` …)
- [ ] **Interactive** advantages (click card → live demo pane):
  - live edit contenteditable
  - part overlay (`data-live` / `{%part%}` labels)
  - multipage deep-link into `/blank/<slug>`
  - export gate status → `/pricing`
  - motion stack note (Webflow+GSAP vs Framer)
  - sparse-checkout one-liner
- [ ] Catalog entries include the new blank

## Live edit + export

- Live edit free: `contentEditable` + `localStorage` edit maps
- Export paid: gate JSON download behind unlock; pricing page demo unlock is OK until Stripe
- Mark demo pay with honesty in UI copy; no fake charge

## Build + live preview

```bash
cd studio
npm install --include=dev
env -u NODE_ENV npm run build

# Live preview (shell often has NODE_ENV=production):
rm -rf .next
# kill leftover next-server on port if EADDRINUSE / 500 required-server-files
env -u NODE_ENV npm run dev   # :3410
# CloakBrowser screenshots → _capture/previews/ when CDP unavailable
```

## Do not

- Treat `studio/` as sparse-checkout template
- Leave studio on old paper/red agency tokens after adopting a light graphic blank DNA
- Ship showcase without the new blank in the catalog list
- Static advantages-only band when user asked to "demo the advantages"
