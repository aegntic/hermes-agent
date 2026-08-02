---
name: muse-studio-launch
description: "Ship Threshold Muse Studio for income: Comfy Flux GGUF, Stripe, public tunnel, FS queue constraints."
---

# Muse Studio Launch

Goal: private $299 commission site live and paid.

## THRESHOLD-INC layout (2026-07-15)

Only two projects under `/home/ae/AE/02_Showcase/THRESHOLD-INC/`:

| Dir | Product |
|-----|---------|
| `studio/` | This skill — Threshold Muse paid atelier (Next 16 + Stripe + Comfy). Nested git `aegntic/threshold-muse-studio`. package.json name: `studio`. |
| `admin/` | Insidher Android + waitlist landing (see `insidher-platform`). |

**Do not reintroduce** a third tree (`muse-studio`, `insidher-studio`). Static ditto clone deleted as redundant; booking UI lives in `studio/app`. User says "merge muse and studio" → keep Muse product code, folder name `studio`, delete clone, leave `admin` alone. Full map: `references/threshold-inc-layout.md`.

## Stack
- Next.js 16 app: `/home/ae/AE/02_Showcase/THRESHOLD-INC/studio`
- ComfyUI GPU path: `comfy-data/ComfyUI` (RTX 5070 Ti)
- Stripe Checkout + webhook → autonomous job
- Job/queue **filesystem backed** (`data/jobs.json`) — not pure serverless-safe

## Verified generation path (2026-07-09)
1. Start Comfy with project venv:
   ```bash
   cd comfy-data/ComfyUI
   ./venv/bin/python main.py --listen 0.0.0.0 --port 8188
   ```
2. Models (download via `./workflows/download-cheap-flux.sh`):
   - `unet/flux1-schnell-Q4_0.gguf` + symlink into `diffusion_models/`
   - `clip/t5xxl_fp8_e4m3fn.safetensors` + `clip_l.safetensors` (+ text_encoders symlink)
   - `vae/ae.safetensors`
3. Smoke:
   ```bash
   python3 scripts/smoke-comfy.py
   # expects comfy-data/ComfyUI/output/muse_smoke_*.png
   ```

### Model pitfalls
- Old config used nonexistent `flux1-schnell-Q4_K_M.gguf`
- `t5xxl-Q3_K.gguf` fails DualCLIPLoaderGGUF: "incompatible with llama.cpp" — use **safetensors fp8 t5**
- GGUF node list is empty until Comfy restart after placing files; also prefers `diffusion_models/`/`text_encoders/` indexes

## Public exposure
- Fastest: `cloudflared tunnel --url http://localhost:3000`
- Set `NEXT_PUBLIC_BASE_URL` to tunnel URL and restart Next (see references/tunnel-restarts-and-named.md for recovery patterns)
- Named CF tunnel for sticky domain later
- Cloudflare Pages alone is **not** enough for FS queue + long Comfy loop

## Restart Resilience (observed patterns)
Quick tunnels and Next dev servers die frequently (QUIC timeouts, SIGTERM from parent, "no recent network activity", graceful shutdowns on signal). The system surfaces these via IMPORTANT background exit notifications.

Always:
- pkill stale (next dev, cloudflared) before restart.
- Start long-lived processes with the terminal tool's `background=true` parameter (shell `&` inside command string is rejected).
- Extract fresh URL from log in follow-up call (rg on the .log).
- Update .env.local NEXT_PUBLIC_BASE_URL, then restart Next so it reloads.
- Verify with `curl /api/health` (it reports the live base_url and comfy.reachable).
- Public curls often 000/404 even when log says "Registered" — local health + manual browser test are authoritative.
- Prefer named tunnels for income work.

See `references/tunnel-restarts-and-named.md` for agent-compatible commands and common failure signatures.

## Stripe income gate
Placeholders in `.env.local` block checkout (`"Stripe secret key is not configured"`).

Need:
```
STRIPE_SECRET_KEY=sk_test_or_live
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_...
STRIPE_WEBHOOK_SECRET=whsec_...
NEXT_PUBLIC_BASE_URL=https://public-url
```
Webhook event: `checkout.session.completed` → `/api/stripe/webhook`

Use a current valid Stripe API version (e.g. "2024-06-20"). Pitfall: future/invented dates like `2026-06-24.dahlia` cause client init failures. Patch in lib/stripe.ts and verify with real keys.

## Orchestration helpers
- Ruflo: store keys under `muse-studio.*` or `studio.*`
- Factory mission: `~/.factory/missions/muse-studio-income/`
- Docs: `docs/GO_LIVE.md` (filesystem paths → `.../THRESHOLD-INC/studio`)
- Cloudflared tunnel **name** may still be `muse-studio` (infra id); local dir is `studio`
- AGY/Claude/droid: workers for review/deploy, not substitute for real Stripe secrets

## Income blockers ranked
1. Real Stripe keys + webhook secret
2. Stable public URL (tunnel flaky / 404 if origin down)
3. Comfy process stay-up with models
4. Optional: delivery email (gallery link currently admin/console)

## Verification checklist
- local :3000 = 200
- local :8188 /system_stats = 200 + UnetLoaderGGUF lists Q4_0
- checkout without keys → controlled JSON error
- smoke-comfy.py → png output
- with keys: end-to-end pay → paid → completed gallery
- health endpoint reports current BASE_URL and comfy.reachable=true

## References
- references/threshold-inc-layout.md — admin + studio only; merge rules; git/size notes
- references/flux-gguf-gotchas.md — model compatibility, venv, folder layout, smoke workflow
- references/tunnel-restarts-and-named.md — quick tunnel lifecycle, failures, recovery, named tunnel migration
- references/stripe-discount-codes.md — coupon path (e.g. DEVSLUTS27)
