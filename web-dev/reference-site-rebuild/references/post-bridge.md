# Post Bridge — probe notes (for rebuilds / compares)

Indie hosted cross-poster (Jack Friks). Core: one caption/media → many accounts.

## Facts

- Platforms (API): twitter, instagram, tiktok, youtube, linkedin, facebook, pinterest, threads, bluesky, google_business
- API: `https://api.post-bridge.com` Bearer key; OpenAPI in Scalar at `/reference` (parse embedded JSON)
- Rate: 10 rps/key; media via signed PUT; API add-on ~$5/mo
- Agent: `post-bridge-hq/agent-mode`, npm `postbridge-cli`, MCP streamable-http (URL may be `mcp.post-bridge.com/mcp` — verify DNS)
- Theme: DaisyUI **emerald**, light creator SaaS
- Marketing often Vercel 429 → Wayback `id_` + API + GitHub
- X strips links from captions; IG/TT need media; YT needs video; GMB no video; independent per-platform results

## vs Postiz

Postiz: self-host + 28+ channels + deeper tools. Post Bridge: thinner SaaS, stronger MCP pitch, API extra cost.

## Lab rebuild

**Postlane** at `/home/ae/AE/01_Laboratory/postiz/postlane` · port 3456 · demo@postlane.app / demo1234  
Local adapters encode the rules above; not live OAuth.

## Competitors used on Postlane compare hub

post-bridge, postiz, buffer, publer, later, hootsuite, typefully, socialbee
