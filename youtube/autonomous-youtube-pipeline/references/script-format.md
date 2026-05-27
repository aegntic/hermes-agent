# Script Format Specification

## JSON Schema

```json
{
  "title": "Video title string",
  "duration_min": 16,
  "word_count": 2441,
  "seo_keywords": ["search", "keywords"],
  "seo_description": "Professional description under 160 chars — no clickbait",
  "thumbnail_concept": "Visual concept description — institutional aesthetic",
  "generated_at": "ISO 8601 timestamp",
  "segments": [
    {
      "timecode_start": "0:00",
      "timecode_end": "0:55",
      "narration": "The spoken narration text for this segment...",
      "visual": "What appears on screen — data viz, stock footage, text overlays...",
      "source": "Data source reference or empty string"
    }
  ]
}
```

## Quality Requirements

### Length & Structure
- **12-16 minutes** target (1,800-2,400 words at 150 WPM)
- **15-22 segments** — each 45-60 seconds
- Each segment: 50-150 words of narration
- Structure: Hook → Surface Story → Hidden Mechanism → Case Studies → Implications → Closing Line

### Narration
- Spoken-word rhythm — vary sentence length
- Read it aloud mentally — must flow naturally
- No YouTube clichés ("in this video", "smash that like", "let's dive in")
- No filler words ("interestingly", "it's worth noting")
- No "today we're going to" — just start
- End with a single memorable line, no CTA

### Visuals
- Each segment specifies what's on screen
- Support and amplify narration, don't just mirror it
- Be specific: "Animated bar chart showing Q1-Q2 vs July-Aug volume dropping 40%" not "Show a chart"
- Cite specific data visualization types

### Sources
- Reference specific institutions, reports, datasets
- At least 60% of segments should have source citations
- Real sources only — no invented references

## AI Generation Pitfalls

When using AI (xAI/Claude/etc.) to generate scripts:

1. **Word count**: Models consistently produce 40-60% of target word count unless given explicit minimums AND structural scaffolding. Must include: "The total word count across ALL segments MUST be at least X words. Each segment should have 50-120 words. With N segments averaging 100 words each, that's Y+ words. Count your words before outputting."

2. **SEO descriptions**: Models default to clickbait/fear-mongering for finance content. Must constrain: "Professional, accurate description — no clickbait, no fear-mongering."

3. **Thumbnail concepts**: Same issue. Constrain: "Clean, professional visual — data-driven, institutional aesthetic. No sensational imagery."

4. **Source hallucination**: Models may invent plausible-sounding sources. The research phase should gather real source material before script generation. Always include specific institution names in the research prompt (SEC, BIS, NY Fed, etc.).

## Example: Verified Script

"The Hidden Trigger That Crashes Markets" — 18 segments, 2,441 words, 16 min, 12 sourced citations.

Segments span: summer volume vacuum → sell order cascade → HFT withdrawal → repo stress → derivatives amplification → Black Monday 1987 case study → 2008/2020 comparisons → regulatory failure → closing line.

Closing line: "Markets do not crash because investors lose confidence. They crash because the system is engineered to withdraw its own liquidity at the exact moment it becomes most necessary."
