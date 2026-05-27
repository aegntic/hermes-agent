# YouTube API "status?key=" Error

## Error
```
{
  "error": {
    "code": 400,
    "message": "'status?key='",
    "errors": [{
      "reason": "unknownPart",
      "location": "part",
      "locationType": "parameter"
    }]
  }
}
```

## Cause
Passing `"status"` as part of the `part` parameter when updating a channel fails because `status` is not a valid part for the `channels.update` endpoint.

## Fix
Split into separate API calls:
- `channels().update(part="snippet", ...)` — channel title, description, keywords
- `channels().update(part="brandingSettings", ...)` — channel branding
- `channels().update(part="status", ...)` — privacy status (if needed)

Each part must be updated separately for the `channels.update` endpoint.

## Date
2026-05-09