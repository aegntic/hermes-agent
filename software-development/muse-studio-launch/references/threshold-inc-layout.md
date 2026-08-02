# THRESHOLD-INC layout

Updated: 2026-07-15

```
/home/ae/AE/02_Showcase/THRESHOLD-INC/
  admin/     # Insidher Android + waitlist landing (was insidher-admin)
  studio/    # Threshold Muse paid atelier (was muse-studio)
```

## Rules for agents

1. **Two projects only.** Never recreate `insidher-studio` (static ditto clone of mersi-architecture) or a third parallel tree.
2. **Merge muse + studio** means: keep Muse product (APIs, Stripe, Comfy, `config.ts`, `data/`, `lib/`), folder name `studio`, delete marketing-only clone. Do not dual-maintain two Next apps.
3. **admin ≠ studio.** Insidher PA (Kotlin vault/SMS/Anita) lives in `admin`. Muse income pipeline lives in `studio`. Shared brand gold (`#c5a46e` / `#C5A26F`) only.
4. **Paths in docs:** `docs/GO_LIVE.md` and `workflows/download-flux-*.sh` must use `.../THRESHOLD-INC/studio`.
5. **Git:** `studio/` has nested `.git` → `github.com/aegntic/threshold-muse-studio`. `admin/` typically tracked by parent AE tree if at all.
6. **Sizes:** `studio` ~22G (ComfyUI + models); `admin` ~0.6G.

## Product one-liners

| Path | One-liner |
|------|-----------|
| `studio` | Upload face → Stripe $299 → Comfy Flux → `/gallery/[id]`; mission 12% log |
| `admin` | Phone-first local vault receptionist; 6-tab Compose; waitlist Next under `landing/` |
