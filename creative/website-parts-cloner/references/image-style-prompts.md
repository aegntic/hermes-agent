# Image style prompts on PartImage

User signal: "include prompt for style of image where appropriate" / cinematic or art-director blanks.

## Rule

For **every** media slot that is not a pure UI chrome icon:

1. `placeholder` (or dedicated style field) describes **photographic / illustration style** + **composition** + **layout role**
2. Not brand names, not "image here"
3. Prefer a shared bank (`IMAGE_STYLE` in `lib/work.ts` or `lib/image-style.ts`) so pages stay consistent
4. Empty `PartImage` UI: short truncated style + optional "style prompt" expand to full text

## Prompt shape

```
[Medium/grade]: B&W film / warm lifestyle / editorial vertical …
[Composition]: full-bleed, 3:4, centered portrait, medium shot …
[Lighting / mood]: soft studio wall, shallow DOF, contemplative …
[Role]: atmospheric identity still / case cover / sticky manifesto card …
[Constraint]: NOT a logo; no client trademarks; generic subject
```

## When required vs optional

| Blank class | Style prompts |
|-------------|---------------|
| Cinematic art-director (Victor class) | **Required** on all PartImage |
| Graphic portfolio (Aki class) | Strongly preferred on hero/work/about |
| Agency / product studio | Preferred on hero + case media |
| SaaS marketing | Preferred on product UI mock roles |

## Anti-patterns

- Hardcoded source CDN `src` in blank mode
- Placeholder = original filename or client name
- Style prompt missing role (agents need *where* it sits in the layout)
- Only one hero styled; work slides left as "upload image"

## PartImage UX (proven: victorfuruya)

- Drop/click upload
- Hover replace/reset when filled
- "style prompt" toggle on empty state shows full `placeholder`
- `data-part` id for design mode

## Capture → style mapping

From `_capture` media inventory / screenshots:

| Observed | Style prompt seed |
|----------|-------------------|
| B&W fashion portrait | desaturated film grade, studio wall, medium shot |
| Warm lifestyle brand | natural light, soft environment, cinematic 16:9 |
| Vertical product still | 3:4 editorial, tactile material |
| Dark seamless headshot | three-quarter crop, fashion lighting |
