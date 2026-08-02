---
name: baoyu
description: Baoyu creative illustration family — unified workflows for article illustrations, knowledge comics, and infographics with consistent Type × Style × Palette, data integrity, prompt reproducibility, and image_generate integration. Use when the user requests any baoyu-style visual content (article illustrations, knowledge comics, infographics, 知识漫画).
category: creative
---

# Baoyu Creative Suite

Unified class-level skill for the Baoyu (宝玉) family of illustration tools adapted for Hermes. All members share core principles, workflow patterns, reference structures, and pitfalls around data fidelity, secret stripping, prompt files as reproducibility records, and `image_generate` usage.

## Shared Principles (Apply to All Baoyu Skills)
- **Data integrity is paramount** — never summarize, paraphrase, or alter source statistics. Preserve exact numbers, terms, and quotes.
- **Strip secrets** — always scan source content for API keys, tokens, or credentials before writing any output file.
- **Prompt files are mandatory** — every illustration/comic page/infographic must have a saved prompt file under `prompts/` before calling `image_generate`. The prompt file is the reproducibility record.
- **`image_generate` is prompt-only** — returns URL only; always download with `terminal` (`curl -fsSL -o ...`). Map aspect ratios correctly (landscape/portrait/square).
- **Use absolute paths for downloads** — never rely on CWD persistence; use full paths or `workdir`.
- **Language handling** — respect user-specified or detected language for all output and prompts.
- **References structure** — each skill maintains its own `references/` for workflows, templates, style galleries, and analysis frameworks.

## When to Use
Trigger on any request involving baoyu-style visuals: "illustrate article", "knowledge comic", "infographic", "知识漫画", "visual summary", "baoyu", or specific baoyu skill names.

## Sub-Workflows

### Baoyu Article Illustrator
Specialized for article illustrations with Type × Style × Palette consistency.
- Types: infographic, scene, flowchart, comparison, framework, timeline
- Styles: notion, warm, minimal, blueprint, watercolor, elegant + full gallery in references
- Presets: edu-visual and others
- Output: outline.md, prompts/NN-*.md, images in article or illustrations/ dir
- Full details absorbed from baoyu-article-illustrator (archived)

### Baoyu Comic (Knowledge Comics)
For educational, biography, tutorial comics (知识漫画).
- Dimensions: Art style (ligne-claire, manga, realistic, ink-brush, chalk, minimalist), Tone (neutral, warm, dramatic...), Layout, Aspect
- Presets: ohmsha, wuxia, shoujo, concept-story, four-panel
- Workflow: Analyze → Storyboard + characters → Prompts → Images (with character descriptions embedded)
- Character consistency via text descriptions in characters/characters.md
- Partial workflows supported (storyboard only, prompts only, etc.)
- Full details absorbed from baoyu-comic (archived)

### Baoyu Infographic
For high-density visual summaries with 21 layouts × 21 styles.
- Layouts: bento-grid (default), linear-progression, binary-comparison, hierarchical-layers, venn-diagram, dashboard, etc. (full gallery in references)
- Styles: craft-handmade (default), claymation, kawaii, cyberpunk-neon, technical-schematic, etc.
- Keyword shortcuts for auto-selection (e.g. "高密度信息大图" → dense-modules)
- Workflow: Analyze → Structured content → Confirm layout+style → Prompt → Image
- Full details absorbed from baoyu-infographic (archived)

## Common Workflow Stages
1. Intake & Analyze source (file or text)
2. Confirm options via `clarify` (one question at a time)
3. Generate structured outline/storyboard/structured-content
4. Write prompt files (mandatory)
5. Generate images via `image_generate` + download
6. Finalize and report

## Pitfalls (Unified)
- Never skip prompt file creation
- Always use absolute paths for curl downloads
- Auto-retry image generation once on failure
- Handle timeout in `clarify` by surfacing defaults visibly
- Respect brand account / OAuth routing issues when applicable (cross-skill)

## References
- Common patterns documented in the archived siblings' references/ (workflow.md, analysis-framework.md, style galleries, prompt templates)
- See individual archived skills for deep-dive templates if needed (recoverable from .archive)

This umbrella replaces the three narrow siblings for discoverability while preserving all session-specific detail via absorption.
