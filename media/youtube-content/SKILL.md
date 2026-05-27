---
name: youtube-content
description: "YouTube transcripts to summaries, threads, blogs."
---

# YouTube Content Tool

## When to use

Use when the user shares a YouTube URL or video link, asks to summarize a video, requests a transcript, or wants to extract and reformat content from any YouTube video. Transforms transcripts into structured content (chapters, summaries, threads, blog posts).

Extract transcripts from YouTube videos and convert them into useful formats.

## Setup

```bash
pip install youtube-transcript-api
```

## Helper Script

`SKILL_DIR` is the directory containing this SKILL.md file. The script accepts any standard YouTube URL format, short links (youtu.be), shorts, embeds, live links, or a raw 11-character video ID.

```bash
# JSON output with metadata
python3 SKILL_DIR/scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# Plain text (good for piping into further processing)
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --text-only

# With timestamps
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps

# Specific language with fallback chain
python3 SKILL_DIR/scripts/fetch_transcript.py "URL" --language tr,en
```

## Output Formats

After fetching the transcript, format it based on what the user asks for:

- **Chapters**: Group by topic shifts, output timestamped chapter list
- **Summary**: Concise 5-10 sentence overview of the entire video
- **Chapter summaries**: Chapters with a short paragraph summary for each
- **Thread**: Twitter/X thread format — numbered posts, each under 280 chars
- **Blog post**: Full article with title, sections, and key takeaways
- **Quotes**: Notable quotes with timestamps

### Example — Chapters Output

```
00:00 Introduction — host opens with the problem statement
03:45 Background — prior work and why existing solutions fall short
12:20 Core method — walkthrough of the proposed approach
24:10 Results — benchmark comparisons and key takeaways
31:55 Q&A — audience questions on scalability and next steps
```

## Workflow

1. **Fetch** the transcript using the helper script with `--text-only --timestamps`.
2. **Validate**: confirm the output is non-empty and in the expected language. If empty, retry without `--language` to get any available transcript. If still empty, tell the user the video likely has transcripts disabled.
3. **Chunk if needed**: if the transcript exceeds ~50K characters, split into overlapping chunks (~40K with 2K overlap) and summarize each chunk before merging.
4. **Transform** into the requested output format. If the user did not specify a format, default to a summary.
5. **Verify**: re-read the transformed output to check for coherence, correct timestamps, and completeness before presenting.

## Batch processing (multiple videos)

When the user has multiple YouTube URLs (e.g. "I have 15 tabs open, summarize them all"):

1. **Try transcripts first** for all URLs in one script (faster than sequential). Use `youtube_transcript_api` with proper instantiation (`ytt_api = YouTubeTranscriptApi()` then `ytt_api.list(vid)` for v1.2+).

2. **If transcripts are IP-blocked** (common on VPS/cloud IPs — `IpBlocked` exception, or yt-dlp says "PO token not provided"), fall back to `yt-dlp --get-title --get-description` for each video. Descriptions often contain timestamps, key points, and full topic breakdowns — enough for actionable summarization.

3. **Pull all titles+descriptions first**, then analyze the batch as a whole to identify themes, overlaps, and priority rankings. Group by theme, then list top actionable items across the batch.

4. **Chrome remote debugging**: if the user has YouTube tabs in a running Chrome instance, check `http://localhost:9222/json/list` for tab URLs. If Chrome wasn't launched with `--remote-debugging-port=9222`, ask the user to paste URLs directly.

5. **Parallel fetching pattern** (when many URLs):
   ```python
   # In execute_code or a script:
   import subprocess, json
   results = []
   for vid in video_ids:
       title = subprocess.run(['yt-dlp', '--get-title', '--no-warnings', f'https://www.youtube.com/watch?v={vid}'], capture_output=True, text=True, timeout=15).stdout.strip()
       desc = subprocess.run(['yt-dlp', '--get-description', '--no-warnings', f'https://www.youtube.com/watch?v={vid}'], capture_output=True, text=True, timeout=15).stdout.strip()
       results.append({'id': vid, 'title': title, 'desc': desc})
   ```

6. **Output format for batch**: group by theme (not video order), rank by actionability, and extract a "top 3 things to do next" section. The user is watching to learn, not to get a chronological list.

7. **Tool extraction from batch**: if the batch analysis surfaces GitHub repos or installable tools the user wants integrated, hand off to the `batch-tool-integration` skill for parallel cloning and skill creation.

## Error Handling

- **Transcript disabled**: tell the user; suggest they check if subtitles are available on the video page.
- **Private/unavailable video**: relay the error and ask the user to verify the URL.
- **No matching language**: retry without `--language` to fetch any available transcript, then note the actual language to the user.
- **Dependency missing**: run `pip install youtube-transcript-api` and retry.
- **IP blocked (youtube-transcript-api)**: `IpBlocked` exception means YouTube is blocking requests from this IP. Fall back to yt-dlp `--get-description` which uses different endpoints. If yt-dlp also blocks, the user must paste descriptions manually or use a proxy.
- **yt-dlp PO token errors**: newer yt-dlp versions require PO tokens for YouTube subtitles. `--get-title` and `--get-description` still work without them. Use `--extractor-args "youtube:player_client=web"` as fallback.
- **youtube-transcript-api v1.2+ API change**: the class must be instantiated first (`ytt_api = YouTubeTranscriptApi()`) before calling `.list(video_id)` and `.find_transcript()`. The old `YouTubeTranscriptApi.get_transcript()` static method still works but `.list_transcripts()` was removed.
