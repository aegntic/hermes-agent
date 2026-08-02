---
name: voice
description: Configure and use Hermes hands-free voice mode and text-to-speech.
category: productivity
triggers:
  - User asks how to turn on voice / hands-free / voice mode
  - User wants replies read aloud (TTS)
  - User asks about STT / push-to-talk / recording key
  - User tries a non-existent flag like --voice-on
---

# Voice Mode in Hermes

Hermes supports two related features:

1. **STT (speech-to-text)** — push-to-talk or continuous listening, transcribed into the chat.
2. **TTS (text-to-speech)** — assistant replies read aloud.

Both are configured in `~/.hermes/config.yaml` under `voice:`, `stt:`, and `tts:`.

## Quick Start

In any interactive Hermes session:

```
/voice on
```

This enables hands-free voice mode: continuous listening, transcription, and spoken replies. No Ctrl+B needed.

To make it the default for new sessions:

```bash
hermes config set voice.mode on
```

Then start a new Hermes session (`/reset` or relaunch).

## Common Mistake

`hermes --voice-on` does **not** exist. The CLI flag is not supported. Use the in-session slash command:

```
/voice on
```

## Configuration

### Voice section

```yaml
voice:
  mode: off              # off | on
  record_key: ctrl+b     # push-to-talk key when not in continuous mode
  max_recording_seconds: 120
  auto_tts: true         # read assistant replies aloud when voice mode is on
  beep_enabled: true
  silence_threshold: 200
  silence_duration: 3
```

- `auto_tts: true` only speaks replies while voice mode is active.
- To get spoken replies without continuous listening, use `/voice tts`.
- To disable: `/voice off`.

### TTS providers

Default is OpenAI (`tts.provider: openai`). Other options: `edge`, `elevenlabs`, `gemini`, `xai`, `mistral`, `neutts`, `piper`.

Example:

```yaml
tts:
  provider: edge
  edge:
    voice: en-US-AriaNeural
```

Edge TTS is free and works without an API key.

### STT providers

```yaml
stt:
  enabled: true
  provider: local
  local:
    model: base
```

Local Whisper (`faster-whisper`) is free. Other providers: `groq`, `openai`, `mistral`, `elevenlabs`.

## Verification

After enabling, run in-session:

```
/voice on
```

Speak a short phrase. Hermes should transcribe it and reply (read aloud if `auto_tts` is on).

## Pitfalls

- `--voice-on`, `--voice on`, and similar are not CLI flags.
- `voice.auto_tts: true` alone does **not** start listening; it only speaks replies once voice mode is already active.
- `/voice on` is a session-level toggle. To make it persistent, set `voice.mode: on` in config and restart.
- Push-to-talk key (`ctrl+b`) only matters when `voice.mode` is not `on`.
