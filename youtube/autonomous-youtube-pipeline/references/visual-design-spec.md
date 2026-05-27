# Visual Design Spec — Systemic Brief

Channel-wide design system for all visual assets (thumbnails, banners, profile, watermarks, video frames).

## Color Tokens

| Token | Hex | Usage |
|-------|-----|-------|
| Background | `#0D0D0D` | Primary background (near-black) |
| Accent | `#00C9A7` | Highlights, data viz, left accent bar |
| Warning | `#FF6B35` | Data callouts, crash/alert elements |
| Data | `#4D9DE0` | Charts, grid lines, secondary elements |
| Text Primary | `#E8E8E8` | Body text, titles |
| Grid/Subtle | `#191919` | Background grid pattern lines |

## Typography

| Role | Font | Weight | Size (typical) | Fallback |
|------|------|--------|----------------|----------|
| Title | Noto Sans | Bold | 64pt | DejaVu Serif Bold |
| Subtitle | Noto Sans | Regular | 28pt | DejaVu Serif |
| Body | Noto Sans | Regular | 18pt | DejaVu Serif |

## Layout Rules

- **16:9 safe zone**: Keep critical content within center 80% (avoid YouTube UI overlap)
- **Thumbnail resolution**: 1280×720px minimum, 95% JPEG quality
- **Profile**: 800×800px, circular crop design (test with YouTube's circle overlay)
- **Banner**: 2560×1440px (TV safe area: 2560×1140 center)
- **Video watermark**: 200×50px, transparent background PNG

## Thumbnail Formula

Split-layout design that works across all finance topics:

```
┌─────────────────────────────────────────────┐
│  LEFT 60%          │  RIGHT 40%              │
│                    │                         │
│  BOLD WHITE TITLE  │  DATA VIZ / CHART /     │
│  (≤4 lines,        │  ABSTRACT ELEMENT       │
│   max 28 chars/    │  (line chart, network   │
│   line)            │   diagram, etc.)        │
│                    │  in teal #00C9A7        │
│  SUBTITLE in       │                         │
│  orange #FF6B35    │  Accent glow /          │
│                    │  geometric elements     │
│                    │  in bottom-right        │
└─────────────────────────────────────────────┘
Background: #0D0D0D with subtle #191919 grid
Left: 8px teal #00C9A7 accent bar at top
```

## Image Generation Prompts

### Master Template (swap `[TITLE]`, `[SUBTITLE]`, `[VISUAL_ELEMENT]`)

```
Prompt: YouTube thumbnail, 1280x720px, dark background #0D0D0D, bold large white sans-serif title text "[TITLE]" on the left two-thirds, smaller orange #FF6B35 subtitle "[SUBTITLE]" beneath it, right third features [VISUAL_ELEMENT] in teal #00C9A7, thin teal accent bar on left edge, subtle dark grid pattern background, clean modern design, professional finance documentary aesthetic, high contrast, no clutter, no faces
```

### Concrete Examples

**Market Crash Episode:**
```
Prompt: YouTube thumbnail, 1280x720px, dark background #0D0D0D, bold large white text "THE HIDDEN TRIGGER" on the left, smaller orange #FF6B35 text "THAT CRASHES MARKETS" beneath, right side shows a dark descending stock chart with a dramatic red crash line, subtle teal #00C9A7 accent glow, thin teal bar on left edge, professional finance documentary aesthetic, high contrast, clean
```

**Central Banking Episode:**
```
Prompt: YouTube thumbnail, 1280x720px, dark background #0D0D0D, bold white text "HOW CENTRAL BANKS" on the left, orange #FF6B35 subtitle "CREATE MONEY FROM NOTHING" beneath, right side shows an abstract network of connected nodes and currency symbols in teal #00C9A7, subtle data grid background, clean professional finance channel aesthetic
```

**Shadow Banking Episode:**
```
Prompt: YouTube thumbnail, 1280x720px, dark background #0D0D0D, bold white text "$68 TRILLION" on the left, orange #FF6B35 subtitle "HIDING IN PLAIN SIGHT" beneath, right side shows translucent layered geometric shapes connected by thin glowing teal #00C9A7 lines representing hidden financial flows, professional documentary aesthetic
```

## Banner Design Spec

```
Prompt: Wide banner image, 2560x1440px, dark background #0D0D0D, left side has "SYSTEMIC BRIEF" in bold white sans-serif with "How systems actually work" subtitle in gray below, right side features abstract teal #00C9A7 network diagram with glowing nodes and thin connecting lines, subtle #191919 grid background, clean and authoritative, Bloomberg-meets-data-viz aesthetic
```

## Profile Picture Spec

```
Prompt: Abstract logo design, interconnected network nodes forming the letter "S" in the center, dark background #0D0D0D, thin glowing lines in teal #00C9A7 connecting the nodes, minimal and geometric, no text, clean vector style, circular composition, suitable for YouTube profile picture, 800x800px
```

## Watermark Spec

```
Prompt: Minimal watermark, transparent background, just the letters "SB" in bold modern sans-serif font, color teal #00C9A7, clean and small, designed for YouTube video corner overlay, 200x50px
```

## Video Frame Guidelines

For Pillow-rendered video segments:
- Resolution: 1920×1080
- Background: `#0D0D0D`
- Title text: `#E8E8E8`, Noto Sans Bold
- Accent elements: `#00C9A7`
- Warning/callout: `#FF6B35`
- Data/chart elements: `#4D9DE0`
- Timecode: top-right corner, small font
- Segment number: bottom-left corner
- Title card: first frame only, larger text, centered