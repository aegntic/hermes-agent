# Portfolio/Gallery Curation Pipeline Pattern

## When to Use
Building a curated portfolio or gallery site from a large archive of images + metadata. Common for:
- Job application portfolios (e.g., xAI Image Tutor)
- Art/gallery showcases
- Photography portfolios
- AI-generated image collections

## Architecture

### Phase Structure
```
Phase 0: Scaffold     -- Create directory structure, input templates
Phase 1: Ingest       -- Validate files, build manifest, detect duplicates
Phase 2: Metadata     -- Tag, cluster, series-group, infer themes
Phase 3: Score        -- Score all images against rubric, produce tiers
Phase 4: Elevation    -- Regenerate/improve high-potential near-misses
Phase 5: Curation     -- Enforce quality thresholds, lock final selection
Phase 6: Writing      -- Generate copy, per-image notes, application support
Phase 7: Site Build   -- Generate static site from selection + copy
Phase 8: Review       -- Final QA, launch checklist
```

### Key Design Decisions
- **CSV as interchange format:** All phases read/write CSV files. Simple, debuggable, no database needed.
- **Slug-based linking:** Images are identified by filename stem (slug). Prompts CSV and manifest link via slug.
- **Theme inference:** Keyword-based theme detection from prompt text. Extend THEME_PATTERNS dict for your domain.
- **Scoring rubric:** Weighted dimensions (composition, lighting, color, etc.). Heuristic-based when no vision AI available.
- **Diversity enforcement:** QC gate prevents over-representation of any single theme.
- **Static site output:** Single HTML file with embedded CSS/JS. No build tools needed. Deployable to any static host.

### Directory Structure
```
project/
+-- input/
|   +-- images/          # Source images
|   +-- favorites/       # Pre-shortlisted subset (optional)
|   +-- prompts.csv      # slug,prompt,date,tool_version,source_folder,notes
|   +-- job-role.md      # Target role criteria
|   +-- preferences.md   # Curation preferences
+-- output/
|   +-- site/            # Final static site
|   |   +-- index.html   # Single-file portfolio
|   |   +-- data.json    # Image data for JS
|   |   +-- images/      # Copied/optimized images
|   +-- manifest.csv     # Full asset manifest
|   +-- scores.csv       # Per-image scores
|   +-- final_selection.csv  # Locked shortlist
|   +-- image_notes.md   # Per-image commentary
|   +-- application_support.md  # Application bullets
|   +-- review_log.md    # QC decisions
+-- scripts/
    +-- intake.py
    +-- metadata.py
    +-- score.py
    +-- curate.py
    +-- write_copy.py
    +-- build_site.py
    +-- final_review.py
```

### Scoring Rubric Template (100 points)

    WEIGHTS = {
        "composition": 20,
        "lighting": 15,
        "color": 10,
        "storytelling": 15,
        "originality": 10,
        "prompt_sophistication": 10,
        "role_relevance": 15,
        "critique_potential": 5,
    }

### Site Design Principles
- Dark-forward palette (near-black background)
- Image-first layout with minimal chrome
- Filterable by theme/tag
- Modal detail view for per-image notes
- Mobile-responsive grid
- No external dependencies (pure HTML/CSS/JS)

### Adaptation Notes
- For real image scoring, replace heuristic-based scoring with vision AI
- For regeneration (Phase 4), use the source image API with session cookies
- For larger archives (100+ images), add pagination to the gallery
- For video content, extend the card template with video embeds
