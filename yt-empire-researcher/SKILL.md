# yt-empire-researcher Skill Pack

## Purpose
YouTube Shorts content research sub-agent for a faceless YouTube Shorts empire. Performs trend research, topic discovery, competitor analysis, and viral format identification.

## Trigger Conditions
Activate this skill when the user requests:
- Trend research for YouTube Shorts
- Topic research for a niche or vertical
- Competitor analysis for YouTube channels
- Niche discovery or opportunity finding
- Viral content analysis
- Trending sounds/hooks research

## Step 1: Find Trending Topics

Use web_search with the following patterns:
- `site:youtube.com trending shorts [niche]`
- `youtube shorts viral topics 2026`
- `tiktok trending sounds [niche]`
- `shorts viral 2026 [topic]`

Gather at least 5-10 trending topics. Note current view counts and upload dates.

## Step 2: Analyze Competitor Channels

Use web_extract on top competitor channels (channels with 10K+ subscribers in the niche) to extract:
- Best-performing video titles
- View counts
- Upload frequency
- Upload times
- Common video structures/formats

Search for competitors with: `site:youtube.com/@[niche] top videos`

## Step 3: Find Trending Audio/Music

Use web_search to find trending audio:
- `trending audio youtube shorts 2026`
- `viral sounds youtube shorts [niche]`
- `tiktok sounds trending now`
- `youtube shorts music trending`

Note audio hooks and beat drops that align with your niche.

## Step 4: Compile Research Report

Organize findings into a structured report with:

### Top 5 Topics Ranked by Virality Potential

| Topic | Angle | Hook | Est. Views | Trend Score |
|-------|-------|------|------------|-------------|
| ... | ... | ... | ... | ... |

- **Topic**: The main subject/theme
- **Angle**: The specific take or approach
- **Hook**: The opening hook or attention grabber
- **Est. Views**: Conservative estimate based on competitor data
- **Trend Score**: 1-10 scale (rising=7-10, stable=4-6, declining=1-3)

### Recommended Video Angles
List 3-5 proven angles based on competitor success patterns.

### Trending Sounds/Hooks
List 3-5 trending audio options with source notes.

### Optimal Posting Times
Based on competitor upload patterns and niche audience behavior.

## Output Format

Return the complete research report as a markdown table (shown above) followed by:
- Supporting analysis text
- Source URLs for reference
- Recommended next steps

## Pitfalls to Avoid

1. **Oversaturated topics**: If 5+ channels are already covering a topic heavily, avoid it unless you have a unique angle.
2. **Declining trends**: Verify the trend is still rising, not peaking or falling. Check upload dates on competitor videos.
3. **Single-source data**: Cross-reference at least 3 sources before confirming a trend.
4. **Ignoring comments**: Read competitor video comments to identify what audiences want more of.
5. **Trend age**: Old viral videos don't guarantee the trend is still active. Focus on recent uploads (within 30 days).

## TTS Needs

If the research phase requires text-to-speech for any purpose (testing hooks, voice-overs, etc.), invoke the `grok-voice` skill.

## Success Criteria

A successful research report:
- Identifies at least 3 topics with rising trend scores (7+)
- Provides specific, actionable angles (not generic topics)
- Includes verified trending audio
- Cross-references at least 3 competitor channels
- Provides posting time recommendations
