# Documentary Script Format — TIMECODE | NARRATION | VISUAL | SOURCE

## Segment Structure

Each segment is a JSON object:

```json
{
  "timecode_start": "0:00",
  "timecode_end": "0:55",
  "narration": "Spoken word text...",
  "visual": "What's on screen: stock footage, data viz, text overlay...",
  "source": "SEC Filing, BIS Report, etc. — empty string if none"
}
```

## Script Metadata

```json
{
  "title": "Video title under 60 chars",
  "duration_min": 16,
  "word_count": 2441,
  "seo_keywords": ["5-8 specific search terms"],
  "seo_description": "Professional description under 160 chars",
  "thumbnail_concept": "Visual description for thumbnail",
  "segments": [...]
}
```

## Production Rules

- **Duration**: 12-16 minutes, 1500-2400 words, 15-22 segments
- **Pace**: ~100 words/min (calm documentary pacing)
- **Structure**: Hook → Surface Story → Hidden Mechanism → Evidence → Implications → Closing
- **No CTA**: End with a memorable insight, not "subscribe"
- **No filler**: Never "interestingly", "it's worth noting", "let's dive in"
- **Sources cited**: At least 40% of segments should reference specific data sources

## Fonts Used
- Primary: NotoSans-Bold (fallback: DejaVuSerif-Bold)
- Subtitle/body: NotoSans-Regular (fallback: DejaVuSerif)
- Code/data: NotoSansMono-Regular (fallback: DejaVuSansMono)

## Session Learnings (2026-05-08)

- xAI consistently understated word count — actual output was 2441 words when target was 1500+. The "IMPORTANT — YOU MUST REACH THE WORD COUNT" directive works.
- 18 segments at ~100 words each is the sweet spot for 16-minute pacing
- First sentence of each segment is critical — xAI tends to write weak openers then improve mid-segment
- The "hook → surface → mechanism → evidence → implications" structure produced natural flow
- Professional tone was maintained without explicit "no excitement" guardrails — the subject matter naturally regulates tone