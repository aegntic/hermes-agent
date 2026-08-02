---
name: claude-obs-studio
description: OBS Studio integration and creative coaching system — WebSocket control, scene management, streaming automation, and daily YouTube content workflow.
---

# OBS Studio Integration & Creative Coach

Complete OBS Studio management system with WebSocket connectivity, intelligent automation, and integrated creative coaching.

## When to Use
- Starting/stopping OBS streams and recordings
- Managing OBS scenes and audio
- Planning daily YouTube content
- Getting content suggestions and production tips
- Tracking content creation streaks

## Core Workflow

### Connection Management

Use `exec` to connect to OBS WebSocket:

```bash
# Test OBS WebSocket connection (default: localhost:4444)
curl -s http://localhost:4444/api/v1/auth | jq .

# Check OBS status via WebSocket
# Requires obs-websocket plugin (OBS 28+) or obs-websocket v5 (OBS 29+)
```

### Stream Control

```bash
# Start streaming (via WebSocket API)
# OBS WebSocket v5:
# {"op": 6, "d": {"requestType": "StartStream"}}

# Start recording
# {"op": 6, "d": {"requestType": "StartRecord"}}

# Stop recording
# {"op": 6, "d": {"requestType": "StopRecord"}}
```

Use `exec` with Python (via `uv`) for WebSocket communication:
```bash
uv run python -c "
import asyncio, websockets, json

async def obs_command(cmd):
    async with websockets.connect('ws://localhost:4444') as ws:
        await ws.send(json.dumps({'op': 6, 'd': {'requestType': cmd}}))
        return json.loads(await ws.recv())

result = asyncio.run(obs_command('GetStats'))
print(result)
"
```

### Scene Management

```bash
# List scenes
uv run python -c "
import asyncio, websockets, json
async def main():
    async with websockets.connect('ws://localhost:4444') as ws:
        await ws.send(json.dumps({'op': 6, 'd': {'requestType': 'GetSceneList'}}))
        print(json.loads(await ws.recv()))
asyncio.run(main())
"

# Switch scene
# {"op": 6, "d": {"requestType": "SetCurrentProgramScene", "requestId": "1",
#   "requestData": {"sceneName": "Gaming Scene"}}}
```

### Audio Control

```bash
# Set volume for a source
# {"op": 6, "d": {"requestType": "SetInputVolume",
#   "requestData": {"inputName": "Microphone", "inputVolumeMul": 0.8}}}

# Mute/unmute
# {"op": 6, "d": {"requestType": "ToggleInputMute",
#   "requestData": {"inputName": "Microphone"}}}
```

## Creative Coaching

### Daily Content Planning
When asked for content ideas, use `web_search` to find trending topics, then suggest:
- Topic ideas based on niche (Technology/Programming by default)
- Content structure and hook suggestions
- Title and thumbnail concepts
- Upload timing recommendations

### Pre-Stream Checklist
1. ✅ OBS running and connected
2. ✅ Audio levels checked
3. ✅ Scene switching tested
4. ✅ Recording destination has disk space
5. ✅ Internet speed test passed (for streaming)
6. ✅ Topic/talking points prepared

### Post-Production Workflow
1. Generate thumbnail ideas (use `image_generate`)
2. Create video metadata (title, description, tags)
3. Get SEO optimization suggestions
4. Plan upload timing for maximum engagement

## Thumbnail Generation

Use `image_generate` for thumbnail concepts:
```
Generate a YouTube thumbnail for [topic] with [style] — eye-catching, high contrast, text overlay "[hook text]"
```

## Analytics & Tracking

Track content creation metrics:
- Daily posting streak
- Total videos created
- Average recording duration
- Best performing content types

## Configuration

### Environment Variables
```bash
OBS_WS_HOST=localhost
OBS_WS_PORT=4444
OBS_WS_PASSWORD=optional_password
```

### Config File (`.obs-studio/config.yaml`)
```yaml
streaming:
  platform: youtube
  quality: 1080p
  bitrate: 6000
  fps: 60

scenes:
  gaming: "Gaming Scene"
  talking: "Talking Head"
  tutorial: "Tutorial Screen"

coaching:
  niche: "Technology / Programming"
  target_length: 15
  daily_goal: 1
```

## Troubleshooting

### Connection Issues
```bash
# Check if OBS is running
pgrep -x obs 2>/dev/null && echo "OBS running" || echo "OBS not running"

# Check WebSocket port
ss -tlnp | grep 4444

# Test connection
curl -s http://localhost:4444
```

## Tools Used
- **exec**: OBS WebSocket communication via Python/curl
- **web_search**: Trending topic research, SEO optimization
- **image_generate**: Thumbnail concepts
- **write**: Save recording metadata, content plans
- **memory_search/memory_get**: Track streaks and content history

## Best Practices

1. **Batch record** — record multiple videos in one session
2. **Template scenes** — reuse scene configurations for consistency
3. **Check disk space** before recording sessions
4. **Test audio** before every stream/recording
5. **Plan content** in advance — morning planning, evening recording
