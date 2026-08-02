# Quality bar + scrap-and-rebuild

User will reject thin blanks: "not even close to previous captures", "scrap it", "try again".

## Pass vs fail

| | FAIL (thin stub) | PASS (ship) |
|--|------------------|-------------|
| Kit | Hand-rolled 3–4 components | Rsync reform/wonder/lorikeet/aki quality kit |
| Text | Sparse labels | Every meaningful node: full PartText prompt craft |
| IA | Home-only or half pages | Full structural multi-page from capture |
| Tokens | Guessed / 8vw type | Pass-2 measured when asked |
| Motion | One fade | Correct types (slider if dots, mask if wipe) |
| Docs | Thin README | PARTS_MANIFEST + AGENTS + prompts |
| Check | Build only | Build + visual vs `_capture` screenshots |

## Scrap protocol

1. Stop patching the stub
2. `rm -rf <slug>` (keep `_capture/<slug>/`)
3. Rsync closest quality blank:
   - multipage cases / PartMotion depth → `reformcollective/`
   - product studio → `wondermakers/`
   - Framer SaaS → `lorikeetcx/`
   - letter-matrix once quality → `akicreate/`
   - cinematic art-director (Satoshi/plate/scale) once quality → `victorfuruya/`
4. Rewrite IA/tokens/routes; delete leftover source routes
5. Pass-2 if needed; build green; screenshot before re-presenting

Proven: akicreate thin passes 1–2 rejected → wipe → rsync reformcollective → Aki rewrite.
Also: victorfuruya shipped at reform depth with IMAGE_STYLE bank + per-component motion table on first quality pass.

## Checklist gate

See also `references/blank-checklist.md` quality bar section (if present) and SKILL Hard constraints §5.
