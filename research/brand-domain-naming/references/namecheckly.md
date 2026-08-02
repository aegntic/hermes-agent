# Namecheckly endpoint (namespace intelligence)

Live domain + social-handle availability from a single HTTPS call. This is the
authoritative signal for brand naming — beats passive DNS/WHOIS because it checks
socials too and returns a per-name composite score.

## Endpoint
```
GET https://namecheckly.com/api/check
  ?name=<brand>            # sanitized: lowercase, [a-z0-9-] only
  &tlds=com,ai,io,co,app
  &platforms=instagram,x,github,tiktok,youtube,linkedin
Header: x-api-key: <key>   # demo key "namecheckly_demo_dev_key", or NAMECHECKLY_API_KEY
```

Response:
```json
{
  "domains":   [{ "domain": "x.app", "available": true, "registerUrl": "..." }],
  "socials":   [{ "platform": "instagram", "status": "available", "profileUrl": null }]
}
```

`status` is `"available"` or taken (then `profileUrl` points at the squatter).

## Calling from a sandbox (Python stdlib)
The `ae namespace` CLI command often isn't built in the installed `ae` bin (it's the
stale aedex data-tool build, no `namespace` verb, and `pnpm build` rebuilds the whole
CLI). Skip that — hit the endpoint directly. Net egress works (DoH works), so:

```python
import json, urllib.request, urllib.parse
def check(name, key="namecheckly_demo_dev_key",
          tlds="com,ai,io,co,app",
          plat="instagram,x,github,tiktok,youtube,linkedin"):
    u = ("https://namecheckly.com/api/check?name=" + urllib.parse.quote(name)
         + "&tlds=" + tlds + "&platforms=" + plat)
    req = urllib.request.Request(u, headers={"x-api-key": key})
    with urllib.request.urlopen(req, timeout=12) as r:
        return json.loads(r.read())
```

## Composite score (mirrors ae namespace logic)
```
dom = 1.0 if .com free else (0.9 if .ai free else (0.7 if any free else 0))
free = count(socials where status=="available") / len(socials)
availability = 0.5*dom + 0.5*free
quality = 1.0 if len<=6 else (0.7 if <=10 else (0.5 if <=14 else 0.3))
         *= 0.6 if has digit; *= 0.7 if has hyphen
composite = round((0.7*availability + 0.3*quality) * 10, 1)
```
Generic words (e.g. "socialskill") score low because all socials are squatted — that's
expected, not a dealbreaker. The decisive axis for an *app* is which `.app`/`.io` is free.

## Key lesson from the social-skills session
- `domain-intel available` gave false "AVAILABLE" on `.app` (WHOIS `whois.nic.google`
  unreachable) and on DNS-empty `.io` (e.g. `socialskills.io` = registered at Porkbun,
  Cloudflare NS, zero DNS records). Always confirm with a live registrar/Namecheckly
  check before declaring a domain free.
- Read the PROJECT first (README, MEMORY.local, hardcoded brand strings). Naming the
  wrong product wastes the whole pass.

## User-facing deep links (from namecheckly.com/llms.txt)
When an agent routes a *user* to check a name themselves (or you need a specific
platform), these are the canonical landers. For programmatic checks, use the
`/api/check` endpoint above — don't scrape the HTML.

Core tools:
- Exact name search: https://namecheckly.com/
- Domain + social bundle: https://namecheckly.com/domain-and-social-media-name-checker
- Developer API docs: https://namecheckly.com/developers
- AI .ai-domain checker: https://namecheckly.com/ai-domain-names

Platform-specific:
- Domain: https://namecheckly.com/domain-name-checker
- Instagram https://namecheckly.com/instagram-username-checker · TikTok https://namecheckly.com/tiktok-username-checker · X https://namecheckly.com/x-username-checker · LinkedIn https://namecheckly.com/linkedin-username-checker · YouTube https://namecheckly.com/youtube-username-checker · Facebook https://namecheckly.com/facebook-username-checker · App Store https://namecheckly.com/app-store-name-checker · Shopify https://namecheckly.com/shopify-domain-name-checker

Full AI guide: https://namecheckly.com/llms-full.txt · OpenAPI: https://namecheckly.com/openapi.yaml

Localized landers (es/pt/de/fr/it/nl/tr) exist but are noise for an AI agent —
the API takes language from the name, not the locale. Skip them unless a user
asks for a non-English surface.
