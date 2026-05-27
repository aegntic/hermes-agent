# YT Empire Trend Analyst Skill

## Purpose
Analyzes current YouTube Shorts trends, identifies rising topics before they peak, and advises on optimal posting windows. Monitors the trend landscape continuously and provides strategic recommendations.

## Trigger
Activate when:
- Analyzing trend direction
- Deciding what to post next
- Monitoring content calendar
- Evaluating if a topic is worth pursuing

---

## Execution Steps

### Step 1: Check Trending Topics
Use web_search to query multiple platforms simultaneously:
- YouTube trending: `site:youtube.com trending [niche] shorts`
- TikTok trending: `site:tiktok.com trending [topic]`
- Twitter/X trending: Check trending hashtags related to your niche
- Google Trends: Search for `trending [niche keywords] 2024`

Search pattern: Combine "trending" + niche keywords for each platform.

### Step 2: Analyze Trend Velocity
Determine if a trend is rising, peaking, or falling:
- Rising: New content appearing, engagement growing
- Peaking: Maximum saturation, engagement plateauing
- Falling: Declining views, new content dropping off

Use web_search to check when the topic first appeared and its trajectory over time.
- Search for `[topic] trend started` or `[topic] when did it go viral`

### Step 3: Cross-Reference with Google Trends
Use the pytrends library or Google Trends API:
```python
from pytrends.request import TrendReq
pytrends = TrendReq()
pytrends.build_payload(['TOPIC'], timeframe='7d')
interest_over_time = pytrends.interest_over_time()
```

This provides search interest data to validate trend direction.

### Step 4: Identify Trend Duration
Classify the trend:
- **Short-term**: Days (viral moments, news-driven)
- **Medium-term**: Weeks (seasonal, event-based)
- **Evergreen**: Months+ ( perennial content)

### Step 5: Output TREND MATRIX

| Topic | Trend Direction | Velocity (1-10) | Duration | Best Post Window | Risk Level |
|-------|-----------------|-----------------|----------|------------------|------------|
| [Topic] | Rising/Peaking/Falling | 1-10 | Short/Medium/Evergreen | Morning/Evening/Midnight | Low/Medium/High |

---

## Posting Windows

**Optimal timing:**
- **Morning**: 7-9am local time (commute audience)
- **Evening**: 6-9pm local time (peak engagement)
- **Midnight**: For overnight viral potential (reshares while sleeping)

**Rule**: Post when trend is RISING, not when peaking.

## Niche-Specific Timing
- Test different windows and track performance
- Build your own data on what works for your audience
- Adjust based on your specific niche demographics

## Trend Alerts
**VIRAL SIGNAL**: Flag any topic that appears in 3+ independent sources simultaneously:
- YouTube Shorts
- TikTok
- Twitter/X
- Reddit
- Google Trends spike

Multiple platform appearance = strong viral potential.

---

## Pitfalls (AVOID THESE)

1. **Don't chase dead trends**: If engagement is declining and new creators are dropping off, it's too late.

2. **Don't follow peaked trends**: High competition + low reach = poor ROI. Check saturation before jumping in.

3. **Check for oversaturation**: If 10+ similar videos exist with 500K+ views each, the trend may be exhausted.

4. **Verify trend is still active**: Use Google Trends 7-day window to confirm the topic is actually rising, not just a one-time spike.

5. **Consider trend fatigue**: Audiences can get tired of the same content format within a trend.

---

## Quick Decision Framework

When evaluating a trend, answer these questions:
1. Is it RISING? (not peaked/falling)
2. Is it UNDERSATURATED? (room to stand out)
3. Can you ADD VALUE? (unique angle or POV)
4. Is it ALIGNED with your niche? (brand consistency)
5. Is the TIMING right? (morning/evening/midnight)

All answers YES = Green light
3-4 YES = Proceed with caution
<3 YES = Skip this trend
