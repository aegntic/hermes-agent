---
name: roadmap-builder
description: "Reusable gamified strategy pathway from %brainstorm to $billions. Static pathway (MD/JSON/HTML) plus interactive MCQ decision board (A–D + E free text), CORE/NEAR/MID/FAR distance colors, impact-on-prior-choices, outcome previews, Three.js 3D graph, and Obsidian vault wikilink export. Use for roadmap, pathway, strategy board, decision tree, or document builder from brainstorm through scale."
---

# Roadmap Builder Core

Class-level skill for **%brainstorm → $billions** pathway shells and interactive strategy decisions.

## Location

```
/home/ae/AE/01_Laboratory/roadmap-builder-core/
  pathway.py   # stage spine, XP, ROADMAP.md + board.html + JSON
  decide.py    # MCQ server, impacts, vault writer, Three.js board
  roadmaps/    # generated product boards
```

## Static pathway

```bash
cd /home/ae/AE/01_Laboratory/roadmap-builder-core
python3 pathway.py "<Product>" \
  --path A-professional \
  --thesis "<one paragraph>" \
  --north-star "<primary metric>" \
  --score 100,40,20,0,0,0,0,0 \
  --out ./roadmaps/<slug>
```

Reload after editing `ROADMAP.json`:

```bash
python3 pathway.py "<Product>" --load ./roadmaps/<slug>/ROADMAP.json --out ./roadmaps/<slug>
```

## Interactive decisions (preferred when user wants choices)

```bash
python3 decide.py --product "<Product>" --port 8765
# open http://127.0.0.1:8765
```

### Required UX (do not degrade without user opt-in)

| Requirement | Implementation |
|-------------|----------------|
| 4 top options + **E** | A–D in `DECISION_BANK`; E always free text / chat |
| Distance to core color | `core` / `near` / `mid` / `far` on each option |
| Impact on prior choices | Side panel from `/api/preview` + `impacts_on_history` |
| Highlight → outcome preview | Preview text + core→far pip viz on hover/focus |
| 3D graph | **Three.js + OrbitControls** (CDN importmap), not 2D canvas |
| Record each step | `roadmaps/<slug>/vault/` Obsidian notes with `[[wikilinks]]` |

**Pitfall — do not re-introduce canvas-only graph.** User explicitly rejected skipping Three.js under ponytail lite. If visual 3D is in scope, ship Three.js (CDN is fine; no npm required). 2D canvas only if user says "lite" / "no 3js".

### Option E

- Key `E` always present; requires non-empty text
- Stored as custom label + vault note + graph node

### Distance colors

- `core` (#ff4d6d) — thesis / path / ship gate
- `near` (#ff9f43) — adjacent stages or major pivot
- `mid` (#feca57) — stage-local
- `far` (#54a0ff) — cosmetic / deferrable

### Obsidian vault

Per decision: `Decision-NNN-<id>.md` + `Stage-<id>.md` + `00-Index.md`.  
See `references/obsidian-vault-export.md`. Three.js board: `references/threejs-decision-board.md`.

## Spine (fixed)

1. `%brainstorm` 2. `$signal` 3. `$wedge` 4. `$mvp` 5. `$pmf` 6. `$engine` 7. `$scale` 8. `$billions`

## Pair with

- `ce-brainstorm` / `ce-strategy` for product content
- GTM Path A/B notes: factory-mission `references/product-path-a-play-vs-adult.md`

Default `DECISION_BANK` is Path A/B · SMS · age · money · AI — clone for other products.

## Do not

- Invent fake XP without user input
- Replace STRATEGY.md
- Serve static HTML only when user asked for MCQ + impact + 3D graph
- Skip Three.js for ponytail when request names 3D/three.js

## Self-check

```bash
python3 decide.py   # no args
python3 pathway.py "X" --out /tmp/rm-x
```
