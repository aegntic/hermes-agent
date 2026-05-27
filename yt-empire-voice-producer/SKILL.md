# yt-empire-voice-producer Skill Pack

## Trigger
When given a script containing timecodes and narration text, produce a complete voice audio file ready for video sync.

## Overview
This skill produces voice narration audio using the Grok TTS API and assembles the final voice track with proper pacing, pauses, and audio formatting. It handles the full pipeline from script to delivery-ready audio.

---

## Step 1: Generate TTS Audio Segments

Use the `grok-voice` skill to generate TTS audio from each narration segment.

**Primary method:** `kie-api-direct` or `grok-voiceover`
- Call the grok-voice skill with the narration text for each script segment
- Extract the audio file path returned by the skill

**Pacing calculation:**
- Target: 2.5 words per second (150 WPM)
- Adjust Grok TTS speed parameter: speed = 1.0 is normal, reduce to ~0.95 for slower delivery
- For short-form content, slight speed increase is acceptable

**Fallback:** If Grok API fails, fall back to `edge-tts`:
```bash
edge-tts --voice en-US-AriaNeural --text "{narration_text}" --write-media {output_path}
```

**Output per segment:** Audio file path for each timecoded segment.

---

## Step 2: Splice Audio Segments with FFmpeg

Assemble multiple audio segments with precise timing to match the script timecodes.

```bash
# Create a concat file listing all segments in order
cat > /tmp/segments.txt << EOF
file 'segment_001.mp3'
file 'segment_002.mp3'
file 'segment_003.mp3'
EOF

# Concatenate with ffmpeg (re-encoding for precise timing)
ffmpeg -y -f concat -safe 0 -i /tmp/segments.txt \
  -c:a pcm_s16le /tmp/voice_raw.wav
```

**Important:** Use `-c:a pcm_s16le` for lossless intermediate to preserve quality before final encoding.

---

## Step 3: Normalize Audio to -16 LUFS

Apply loudness normalization to ensure consistency across all videos.

```bash
ffmpeg -y -i /tmp/voice_raw.wav \
  -af loudnorm=I=-16:TP=-1.0:LRA=11 \
  -ar 48000 -ac 2 \
  /tmp/voice_normalized.wav
```

**Specs:**
- Integrated loudness: -16 LUFS
- True peak: -1.0 dB
- Loudness range: 11 LU

---

## Step 4: Mix Ambient Background Track

Add an ambient background track at -20dB below the voice level.

```bash
# Mix voice (normalized) with ambient background
ffmpeg -y -i /tmp/voice_normalized.wav -i /path/to/ambient_bg.mp3 \
  -filter_complex "[0:a][1:a]amix=inputs=2:duration=first:weights=1.0 0.1[aout]" \
  -map "[aout]" \
  /tmp/voice_with_bg.wav
```

**Note:** The weight of 0.1 approximates -20dB reduction for the background track.

---

## Step 5: Export Final MP3 with ID3 Tags

Export as MP3 192kbps with proper metadata.

```bash
ffmpeg -y -i /tmp/voice_with_bg.wav \
  -c:a libmp3lame -b:a 192k \
  -ar 48000 -ac 2 \
  -metadata title="{video_title}" \
  -metadata artist="YouTube Shorts Empire" \
  -metadata album="YouTube Shorts Empire" \
  {output_path}
```

---

## Output

Return the following information:
- **Final audio file path:** Full path to the output MP3
- **Duration in seconds:** Total duration of the final audio
- **Timing adjustments made:** Any adjustments applied to match video duration

---

## Audio Specifications

| Parameter | Value |
|-----------|-------|
| Sample rate | 48 kHz |
| Channels | Stereo |
| Integrated loudness | -16 LUFS |
| True peak | -1.0 dB |
| Background music level | -20 dB below voice |
| Bitrate | 192 kbps |
| Format | MP3 |

---

## Timing Verification

After generating the final audio, verify duration matches video duration:
- Target tolerance: within 0.5 seconds
- If mismatch detected, adjust Grok TTS speed parameter slightly (+/- 0.05) and regenerate

```bash
# Get audio duration
ffprobe -v error -show_entries format=duration -of csv=p=0 {audio_file}
```

---

## Pitfalls

1. **Grok API failure:** Fall back to `edge-tts` immediately without interrupting the workflow
2. **Duration mismatch:** If final audio exceeds 0.5s tolerance from video duration, regenerate with adjusted TTS speed
3. **Silent segments:** Ensure narration pauses are explicitly included in the script (e.g., "[pause 0.5s]") for proper timing
4. **Background track length:** Ambient track should be longer than voice track; it will be truncated automatically by amix
5. **ID3 tags:** Ensure all three tags (title, artist, album) are set to "YouTube Shorts Empire" for brand consistency
