# Capture fields (full-depth)

Write under `_capture/<slug>/` (gitignored).

## summary.json

- `origin`, `capturedAt`, `pageCount`, `paths[]`, `graph{path: outs[]}`, `errors[]`

## pages.json (per page)

- `url`, `path`, `meta` (title, description, ogImage, canonical, lang)
- `nav[]`, `footerLinks[]`, `links[]`
- `sections[]`: tag, id, className, bbox, text (≤800), headings[{tag,text,styles}], imgs[]
- `textNodes[]`: tag, text, styles (fontSize/weight/tracking/lineHeight/color/family/opacity/transform)
- `media`: images, videos, background-url elements
- `tokens`: bodyBg/color/font, `cssVars` (`--*`)
- `motion.animEls[]`, `motion.keyframes[]`, `motion.libs` (gsap, ScrollTrigger, lenis, loco, barba, three, webflow, next, scripts[])
- `screenshot_desktop`, `screenshot_mobile`, optional `mobile` metrics

## ia.json (compact authoring view)

Per path: title, description, nav, headings, textSamples (h1–h3,p,blockquote), mediaCounts, libs, animCount, tokens

## motion-timeline.json

Home only: samples at scroll pct 0 / 0.15 / 0.35 / 0.55 / 0.75 / 0.95 with in-viewport opacity/transform outliers

## Crawl rules

- Same origin only; normalize trailing slash; skip asset extensions
- Retry `ERR_NETWORK_CHANGED` (3–4 attempts)
- Scroll step ~0.7 viewport, wait for lazy load
- Cap pages (default 40) but prefer exhausting primary nav + case studies for agencies
