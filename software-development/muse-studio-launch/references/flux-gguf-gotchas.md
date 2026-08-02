# Flux GGUF Gotchas (ComfyUI-GGUF)

Session-derived production notes for autonomous Flux Schnell services (2026-07).

## Model Requirements
- Unet: flux1-schnell-Q4_0.gguf (works with UnetLoaderGGUF)
- Text encoders: MUST use safetensors fp8 for T5
  - t5xxl_fp8_e4m3fn.safetensors
  - clip_l.safetensors
- VAE: ae.safetensors

## Why GGUF T5 Fails
DualCLIPLoaderGGUF (and related GGUF clip loaders) call into llama.cpp loader for text models. Many Q* GGUF files for T5 are incompatible.

Error:
"This gguf file is incompatible with llama.cpp!
Consider using safetensors or a compatible gguf file
(/path/to/t5xxl-Q3_K.gguf)"

Solution: use the fp8 safetensors variant from comfyanonymous/flux_text_encoders.

## Folder Layout for Discovery
GGUF loaders (UnetLoaderGGUF, DualCLIPLoaderGGUF) scan:
- diffusion_models/ for unet GGUF
- text_encoders/ for clip/T5

Create symlinks:
```bash
ln -sfn ../unet/flux1-schnell-Q4_0.gguf models/diffusion_models/
ln -sfn ../clip/t5xxl_fp8_e4m3fn.safetensors models/text_encoders/
ln -sfn ../clip/clip_l.safetensors models/text_encoders/
```

## Venv vs System Python
System python3 often lacks or has conflicting versions of:
- comfy_aimdo
- blake3
- proper torch + gguf bindings

Always create/use project venv:
```bash
cd comfy-data/ComfyUI
uv venv venv
uv pip install --python venv/bin/python -r requirements.txt
uv pip install --python venv/bin/python comfy-aimdo blake3
./venv/bin/python main.py ...
```

## Restart Required
After adding models or symlinks, full restart of the Comfy process is required before `/object_info` and node loading see the new files.

## Minimal Working Smoke Workflow Nodes
UnetLoaderGGUF + DualCLIPLoaderGGUF (flux) + VAELoader + CLIPTextEncode + FluxGuidance + KSampler (steps:4, cfg:1.0, scheduler:simple) + VAEDecode + SaveImage.

## Related
See main SKILL.md for full income path checklist and download script pattern.