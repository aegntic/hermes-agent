# Autonomous AI Visual Service Pipeline (ComfyUI + Flux)

Condensed pattern from production deployment of Threshold Muse Studio (high-class boudoir image service).

## Core Flow (Autonomous, Zero Manual Steps After Payment)
1. Client: upload face refs + email → /api/upload saves to fs, creates job in data/jobs.json
2. Stripe Checkout created → redirect
3. Webhook: `checkout.session.completed` → update job "paid" → call retryJob(3 attempts)
4. Inside retry:
   - For each face: read fs buffer → POST /upload/image to Comfy → get filename
   - Build inline workflow JSON (Flux CheckpointLoader + CLIPText + LoadImage face ref + IPAdapterApply for consistency + KSampler + VAEDecode + SaveImage)
   - POST /prompt → get prompt_id
   - Poll /history/{prompt_id} (5s, up to 60x)
   - Extract outputs.images filenames
   - Copy from Comfy output/ to data/results/
5. Log mission: 12% (6% single fathers public schools + 6% OSS AI devs) to data/mission.log (email privacy scrubbed)
6. "Email"/delivery: console log + /gallery/{jobId} link (server component embeds base64 for zero deps)

## Persistence (Ponytail MVP)
- jobs.json + mission.log (fs, append-only)
- Privacy: email -> "ab***@domain"
- Note: ephemeral on Vercel/serverless — upgrade to Blob/KV when traffic justifies. Use for dev + self-host first.

## Self-Healing
- queue.retryJob(jobId, fn, max=3) with exponential backoff
- Comfy: docker-compose restart: unless-stopped + healthcheck (or native pid monitor + background restart)
- Queue pause on consecutive failures

## White-Label
Single `config.ts` export:
- brand (name, tagline, accent)
- pricing (cents)
- mission (rate + allocations)
- comfy (endpoint, timeout)
- stripe keys (env)
- admin pass

Change once, redeploy.

## Test Without Full Models (Disk / Time Constraints)
- Pre-seed jobs.json + copy placeholder image to results/
- Gallery / transparency / admin work immediately
- Real run requires flux1-dev.safetensors (or schnell) + IPAdapter models in comfy-data/ComfyUI/models/
- Always verify gallery renders + mission.log appends before claiming E2E

## Comfy Integration Details
- Native venv install + `nohup python main.py --listen 0.0.0.0 --port 8188`
- Or docker with nvidia + volumes for custom_nodes + models + input/output
- Nodes: ComfyUI-Manager + ComfyUI_IPAdapter_plus (git clone to custom_nodes)
- Workflow kept inline JSON (no external .json files)
- Face lock: LoadImage(ref) → IPAdapterApply(weight 0.8)
- Poll pattern beats websockets for simple agents

## Deployment
- gh repo create --private --source=. --push
- Vercel (or Cloudflare/Netlify): set COMFY_ENDPOINT (remote if needed), Stripe keys, ADMIN_PASS
- For full: external Comfy (RunPod / Vast / self VPS) + signed URLs for results

## Pitfalls
- Model size: 12-23GB+ — always have placeholder path
- Serverless fs: jobs/results disappear on cold start — document upgrade
- Comfy GPU: native torch or docker nvidia required; CPU fallback useless for Flux
- Workflow fragility: hardcode seed/steps/cfg for "hardened"; expose in config later
- Auth: never commit secrets; .env.example only

## Ponytail Notes
- fs + inline JSON > Prisma/DB + workflow files for first ship
- background=true + separate poll curls for long-lived servers
- base64 embed > extra static serving for gallery
- One config.ts > scattered envs
- Demo job pre-seed > "coming soon" pages

Use when building any autonomous payment → AI generation → private delivery service.
