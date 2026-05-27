# yt-empire-video-editor Skill Pack

## Trigger

Given an audio file path, a script with timecodes and visual suggestions, and a topic string, produce a finished 9:16 vertical YouTube Shorts video.

## Video Specs

- Resolution: 1080x1920 (9:16 vertical)
- Frame rate: 30 fps
- Codec: H.264 (libx264)
- Duration: 15-60 seconds
- Color space: yuv420p
- Pixel format: yuv420p

## Pipeline (MoviePy + ffmpeg)

### Step 1: Parse Script & Audio

- Read the input script as a list of segments: `{start, end, text, visual_suggestion}`
- Probe the audio file with ffprobe to get sample rate and duration
- Compute word-level timestamps using a simple syllable/word duration estimator or use a TTS-aligned transcript if available
- Validate total duration is between 15s and 60s

### Step 2: Fetch B-Roll Clips from Pexels

Use the Pexels public video API. No authentication required for video clip downloads.

```python
import requests
import re

def fetch_pexels_clip(query: str, duration_min: int = 5, duration_max: int = 15) -> str | None:
    search_url = "https://api.pexels.com/videos/search"
    params = {"query": query, "per_page": 5, "orientation": "portrait"}
    headers = {"Authorization": None}  # Pexels public API needs no auth for video clips
    try:
        resp = requests.get(search_url, params=params, timeout=10)
        resp.raise_for_status()
        videos = resp.json().get("videos", [])
        for v in videos:
            dur = v.get("duration", 0)
            if dur >= duration_min and dur <= duration_max:
                video_files = v.get("video_files", [])
                # Prefer portrait, 1080p
                for vf in sorted(video_files, key=lambda x: x.get("width", 0), reverse=True):
                    if vf.get("width") == 1080 and vf.get("height") == 1920:
                        return vf["link"]
                # Fallback to best available
                if video_files:
                    best = sorted(video_files, key=lambda x: x.get("width", 0), reverse=True)[0]
                    return best["link"]
    except Exception:
        pass
    return None
```

- Download the clip to a temp file using `requests.get(stream=True)`
- Use ffmpeg to trim the clip to the required duration: `ffmpeg -i input.mp4 -t DURATION -c:v libx264 -an output.mp4`
- Scale to 1080x1920: `ffmpeg -i input.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" -t DURATION output.mp4`

### Step 3: Kinetic Typography (Faceless Format)

For each script segment, render animated text overlays using MoviePy `TextClip`:

- Use bold sans-serif font (e.g., `fonts/Arial-BoldMT.ttf` or `fonts/Helvetica-Bold.ttf` on Linux find via `fc-list`)
- Fallback to DejaVu Sans Bold if system fonts unavailable
- Slide-in animation: text enters from left with `pos` tween, holds, exits left
- Pulse animation for key stats: scale from 1.0 → 1.15 → 1.0 over 0.3s using `scale` tween
- All animations use linear interpolation over 0.4-0.8s transitions

```python
from moviepy import *
import numpy as np

def make_kinetic_text(text: str, duration: float, color: str = "#00D9FF", stroke_color: str = "#000000") -> CompositeVideoClip:
    txt_clip = TextClip(
        text,
        font="fonts/Arial-BoldMT.ttf",
        font_size=72,
        color=color,
        stroke_color=stroke_color,
        stroke_width=3,
        method="caption",
        size=(900, None),
        duration=duration,
    )
    # Slide in from left
    txt_clip = txt_clip.with_effects([
        vfx.MakeAtAlphaMove(txt_clip, fps=30, x_start="left", x_end="center", duration=0.5),
    ])
    return txt_clip
```

### Step 4: Caption Tracks

- For each word group (3-5 words), create a `TextClip` with the word highlighted
- Position: bottom 15% of frame, centered
- Sync to audio using precomputed word timestamps
- Every key word gets its own caption burst (0.4-0.8s per caption)
- Font: bold sans-serif, size 60, color white with magenta (#FF006E) accent on key words

```python
def make_caption_clip(word: str, start: float, end: float, is_key: bool = False) -> TextClip:
    color = "#FF006E" if is_key else "#FFFFFF"
    clip = TextClip(
        text=word.upper(),
        font="fonts/Arial-BoldMT.ttf",
        font_size=60,
        color=color,
        stroke_color="#000000",
        stroke_width=2,
        method="caption",
        size=(900, None),
        duration=end - start,
    )
    clip = clip.with_effects([vfx.CrossFadeIn(0.05), vfx.CrossFadeOut(0.05)])
    return clip.with_start(start)
```

### Step 5: Composite Voice Audio

- Load voice audio: `AudioFileClip(audio_path)`
- Composite into final audio mix: voice on top, music bed (optional) below
- Normalize audio: `audio.fx(afx.AudioNormalize())`

```python
voice_audio = AudioFileClip(audio_path)
voice_audio = voice_audio.with_effects([afx.AudioNormalize()])
```

### Step 6: Intro Card (1.5s)

- Black background
- Channel name: centered, bold, white, 80px
- Topic title: centered below, cyan #00D9FF, 60px
- Optional: subtle fade-in and fade-out (0.3s each)
- Font: bold sans-serif

```python
def make_intro_clip(channel_name: str, topic: str) -> CompositeVideoClip:
    bg = ColorClip(size=(1080, 1920), color=(0, 0, 0)).with_duration(1.5)
    channel_text = TextClip(
        channel_name,
        font="fonts/Arial-BoldMT.ttf",
        font_size=80,
        color="#FFFFFF",
        method="caption",
    ).with_duration(1.5).with_effects([vfx.CrossFadeIn(0.3), vfx.CrossFadeOut(0.3)])
    topic_text = TextClip(
        topic,
        font="fonts/Arial-BoldMT.ttf",
        font_size=60,
        color="#00D9FF",
        method="caption",
    ).with_duration(1.5).with_effects([vfx.CrossFadeIn(0.3), vfx.CrossFadeOut(0.3)])
    return CompositeVideoClip([bg, channel_text, topic_text], size=(1080, 1920))
```

### Step 7: Outro Card (2s)

- Black background with call-to-action text
- "Follow for more!" or custom prompt
- Magenta #FF006E accent
- Fade in/out

```python
def make_outro_clip(prompt: str = "Follow for more!") -> CompositeVideoClip:
    bg = ColorClip(size=(1080, 1920), color=(0, 0, 0)).with_duration(2.0)
    cta = TextClip(
        prompt,
        font="fonts/Arial-BoldMT.ttf",
        font_size=72,
        color="#FF006E",
        method="caption",
    ).with_duration(2.0).with_effects([vfx.CrossFadeIn(0.3), vfx.CrossFadeOut(0.3)])
    return CompositeVideoClip([bg, cta], size=(1080, 1920))
```

### Step 8: Composite Full Video with MoviePy

```python
from moviepy import *
import numpy as np

def build_video(
    audio_path: str,
    script_segments: list[dict],
    broll_clips: list[VideoFileClip],
    intro_duration: float = 1.5,
    outro_duration: float = 2.0,
    output_path: str = "output.mp4",
) -> dict:
    # Build caption clips
    caption_clips = []
    for seg in script_segments:
        is_key = seg.get("is_key", False)
        cap = make_caption_clip(seg["text"], seg["start"], seg["end"], is_key)
        caption_clips.append(cap)

    # Build kinetic typography clips
    kinetic_clips = []
    for seg in script_segments:
        kt = make_kinetic_text(seg["text"], seg["end"] - seg["start"])
        kt = kt.with_start(seg["start"])
        kinetic_clips.append(kt)

    # Build B-roll sequence (trimmed clips matched to segments)
    broll_composite = []
    broll_start = intro_duration
    for i, clip in enumerate(broll_clips):
        seg = script_segments[i]
        dur = seg["end"] - seg["start"]
        trimmed = clip.subclipped(0, min(dur, clip.duration))
        trimmed = trimmed.resized((1080, 1920))
        trimmed = trimmed.with_start(broll_start)
        broll_composite.append(trimmed)
        broll_start += dur

    # Load voice audio
    voice = AudioFileClip(audio_path).with_effects([afx.AudioNormalize()])

    # Full composite
    all_video = [bg] + broll_composite + kinetic_clips + caption_clips
    full_video = CompositeVideoClip(all_video, size=(1080, 1920)).with_audio(voice)

    # Write intermediate (will re-encode with ffmpeg)
    full_video.write_videofile(
        "temp_composite.mp4",
        fps=30,
        codec="libx264",
        audio=False,  # audio handled separately
        preset="ultrafast",
    )
    return {"temp": "temp_composite.mp4", "audio": audio_path}
```

### Step 9: Final Encode with ffmpeg (H.264, CRF 23, tune film)

Use Python `subprocess` to run the final ffmpeg encode. This produces the smallest, most compatible file.

```python
import subprocess
import os

def encode_final_video(temp_video_path: str, audio_path: str, output_path: str) -> dict:
    cmd = [
        "ffmpeg",
        "-y",
        "-i", temp_video_path,
        "-i", audio_path,
        "-c:v", "libx264",
        "-crf", "23",
        "-tune", "film",
        "-preset", "medium",
        "-profile:v", "high",
        "-level", "4.1",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-r", "30",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {result.stderr}")
    return {"output_path": output_path}
```

### Step 10: Validate Output with ffprobe

```python
import subprocess

def validate_video(output_path: str) -> dict:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration,size,bit_rate",
        "-show_entries", "stream=codec_name,width,height,r_frame_rate",
        "-of", "json",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {result.stderr}")
    info = json.loads(result.stdout)
    # Validate specs
    streams = info.get("streams", [])
    fmt = info.get("format", {})
    duration = float(fmt.get("duration", 0))
    size_bytes = int(fmt.get("size", 0))
    size_mb = size_bytes / (1024 * 1024)
    # Check dimensions
    for s in streams:
        if s.get("codec_type") == "video":
            w = s.get("width")
            h = s.get("height")
            if w != 1080 or h != 1920:
                raise ValueError(f"Wrong dimensions: {w}x{h}, expected 1080x1920")
    if not (15 <= duration <= 60):
        raise ValueError(f"Duration {duration:.1f}s outside 15-60s range")
    if size_mb > 100:
        raise ValueError(f"File size {size_mb:.1f}MB exceeds 100MB limit")
    return {
        "output_path": output_path,
        "duration": round(duration, 2),
        "size_mb": round(size_mb, 2),
    }
```

## Typography Rules

- Primary font: bold sans-serif (Arial Bold, Helvetica Bold, or DejaVu Sans Bold)
- Sizes: 80px (intro channel name), 60px (intro topic / outro CTA), 72px (kinetic text), 60px (captions)
- Alignment: centered for intro/outro, left-aligned or centered for captions
- Stroke: 2-3px black stroke on all text for legibility against any background
- Color mapping:
  - White (#FFFFFF): standard captions
  - Cyan (#00D9FF): channel name, topic title, kinetic text accents
  - Magenta (#FF006E): key word highlights, outro CTA

## Color Palette

- Background: #000000 (pure black)
- Accent 1: #00D9FF (neon cyan)
- Accent 2: #FF006E (neon magenta)
- Caption text: #FFFFFF with #000000 stroke
- High contrast for dark mode mobile viewing

## Motion

- Ken Burns effect on still images: slow zoom (scale 1.0 → 1.08) over 3-5s using `fx.zoom_in` and position tween
- Slide-in text: 0.4-0.8s ease-in-out from off-screen to final position
- Key stat pulse: scale 1.0 → 1.15 → 1.0 over 0.3s
- Crossfade transitions between B-roll clips: 0.2s crossfade
- Intro/outro: 0.3s fade-in and fade-out

## Output

Returns a dictionary:
```python
{
    "output_path": "/path/to/final_video.mp4",
    "duration": 32.5,       # seconds
    "size_mb": 18.3,        # megabytes
}
```

## Pitfalls

- **File size > 100MB**: YouTube Shorts limit is 100MB. Always use `-crf 23` and `-preset medium` for H.264. Re-encode with higher CRF (e.g., 26) if needed.
- **Wrong aspect ratio**: Always use `scale=1080:1920` + `pad` to force portrait. Pexels clips may be landscape.
- **Audio sync drift**: Keep video segments short (5-15s each) and use subclipped B-roll to match script timing exactly.
- **Missing fonts**: Always provide a fallback font path or use system font discovery via `fc-list`. Test on a fresh environment.
- **Pexels rate limits**: Add a 1s sleep between requests. Cache downloaded clips to disk.
- **Memory on long videos**: MoviePy loads all clips into RAM. For videos > 30s, process in chunks and delete temp files aggressively.
- **ffmpeg codec compatibility**: Use `-profile:v high -level 4.1` for maximum compatibility. Avoid `-tune film` on content with lots of text (can cause banding on text).
- **Always validate**: Run ffprobe on the output before declaring done. Check duration, dimensions, and file size programmatically.

## Example Usage

```python
script_segments = [
    {"start": 0.0, "end": 3.5, "text": "Did you know?", "is_key": True},
    {"start": 3.5, "end": 7.0, "text": "Sleep is the #1 productivity hack", "is_key": True},
    {"start": 7.0, "end": 11.0, "text": "Elon Musk sleeps 6 hours a day", "is_key": False},
    {"start": 11.0, "end": 16.0, "text": "And he built 3 billion-dollar companies", "is_key": True},
]

broll_clips = [
    fetch_pexels_clip("person sleeping"),
    fetch_pexels_clip("business office morning"),
    fetch_pexels_clip("tech entrepreneur interview"),
    fetch_pexels_clip("rocket launch"),
]

result = build_video(
    audio_path="/path/to/voiceover.mp3",
    script_segments=script_segments,
    broll_clips=broll_clips,
    output_path="output/shorts_final.mp4",
)
print(result)  # {"output_path": "output/shorts_final.mp4", "duration": 18.5, "size_mb": 12.1}
```
