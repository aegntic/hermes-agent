# YT Empire Analytics Skill

## Purpose
Tracks YouTube Shorts performance metrics, analyzes what content is working, and feeds insights back into the content planning loop. Maintains empire metrics in a Google Sheet.

## Trigger
- **Daily**: After new video performance data is available (cron: `0 9 * * *`)
- **Weekly**: Every Monday for the weekly performance report
- **Monthly**: First day of month for the monthly wrap-up
- **On-demand**: When new video data is available mid-day

## Data Sources
- **YouTube Data API v3**: `channels`, `videos`, `search` endpoints
- **Google Sheets API v4**: Empire dashboard spreadsheet

## Metrics Tracked Per Video
| Metric | Field |
|--------|-------|
| Views | `statistics.viewCount` |
| Watch time (minutes) | `statistics.watchTime` (estimated from retention) |
| Likes | `statistics.likeCount` |
| Comments | `statistics.commentCount` |
| Shares | `statistics.shareCount` (if available) |
| Click-through rate (CTR) | `snippet.tags`, `statistics.impressionClickCount` |
| Audience retention graph | `analyticsreports.retentionReport` |
| Publish timestamp | `snippet.publishedAt` |
| Topic | Assigned manually or via video category |
| Niche | Channel niche classification |
| Hashtags used | Extracted from `snippet.description` |
| Grok voice style | Config ID used for A/B testing |

## Execution Steps

### Step 1: Fetch Latest Stats
```python
# Get all published video IDs from the channel
videos = youtube.search().list(
    part='snippet',
    channelId=CHANNEL_ID,
    type='video',
    maxResults=50
).execute()

# Fetch statistics for each video
video_ids = [v['id']['videoId'] for v in videos['items']]
stats = youtube.videos().list(
    part='statistics,snippet,contentDetails',
    id=','.join(video_ids)
).execute()
```

### Step 2: Compare Against Historical Averages
Pull the last 30 days of data from Google Sheet. Calculate niche-specific benchmarks:
- Avg views per video for niche
- Avg engagement rate (likes+comments/views) for niche
- Avg CTR for niche
- Avg watch time for niche

Flag videos that are **>1.5x or <0.5x** the niche average.

### Step 3: Identify Top 3 and Bottom 3
Sort by **engagement rate** (not raw views). Identify patterns:
- Same hook formula?
- Same thumbnail style?
- Same posting time?
- Same voice style?
- Same topic?

### Step 4: Calculate Key Ratios
```
engagement_rate = (likes + comments) / views
comment_rate = comments / views
share_ratio = shares / likes
ctr = clicks / impressions
```

Flag any video with engagement_rate > 5% (viral signal).

### Step 5: Update Google Sheet
Append new row to `Empire_Dashboard` sheet:
```
| Video ID | Title | Publish Date | Views | Watch Time | Likes | Comments | Shares | CTR | Engagement Rate | Topic | Niche | Hashtags | Voice Style |
```

Update within **1 hour** of new data availability.

### Step 6: Generate Insight Report
Output a text summary with:
- Top 3 performing videos and WHY (hook, topic, timing)
- Bottom 3 performing videos and WHY (what's missing)
- Best performing posting time
- Best performing topic type
- Recommended adjustments for next week's content plan

## Output
1. **Google Sheet**: Updated row for each video in `Empire_Dashboard`
2. **Text Summary Report**: Insights for the content planning team

## Weekly Report Format
```
WEEKLY REPORT — [Week of YYYY-MM-DD]
=====================================
Top Video: [Title] ([views] views, [engagement_rate]% engagement)
Worst Video: [Title] ([views] views, [engagement_rate]% engagement)
Best Posting Time: [Day] at [HH:00] ([avg_views] avg views)
Best Topic Type: [Topic] ([avg_engagement]% avg engagement)

WHAT'S WORKING:
- [Insight 1]
- [Insight 2]

WHAT'S NOT WORKING:
- [Insight 1]
- [Insight 2]

RECOMMENDED ADJUSTMENTS:
1. [Adjustment 1]
2. [Adjustment 2]
3. [Adjustment 3]
```

## A/B Testing Framework
Track these dimensions for continuous improvement:

| Dimension | Options | Success Metric |
|-----------|---------|----------------|
| Hook formula | Question / Stat / Story / Shock | Watch time, retention |
| Thumbnail style | Face / Text / Product / Action | CTR |
| Topic | [List per niche] | Engagement rate |
| Posting time | Morning / Afternoon / Evening / Night | Views, engagement |
| Voice style (Grok) | Config A / B / C | Watch time, completion rate |

**Feed learnings back into the `scriptwriter` skill** via shared metrics file at `~/.hermes/skills/yt-empire-analytics/ab_insights.json`.

## Pitfalls
- **Do NOT draw conclusions from <7 days of data** — wait for the data to stabilize
- **Views alone don't matter** — engagement rate (likes+comments/shares) is the real signal
- **Update sheet within 1 hour** of new data — stale data produces bad decisions
- **Segment by niche** — a finance video and a comedy video should not be compared directly
- **Watch for outliers** — one viral video can skew all averages; use median, not mean

## Configuration
```bash
YOUTUBE_API_KEY=...
GOOGLE_SHEETS_ID=...
CHANNEL_ID=...
```

## Files
- `~/.hermes/skills/yt-empire-analytics/SKILL.md` — This file
- `~/.hermes/skills/yt-empire-analytics/ab_insights.json` — A/B test learnings
- `~/.hermes/skills/yt-empire-analytics/dashboard.py` — Main script
