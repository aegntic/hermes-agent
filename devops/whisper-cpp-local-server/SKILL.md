---
name: whisper-cpp-local-server
description: Deploy and maintain a persistent local whisper.cpp HTTP server with CUDA acceleration on Linux. Covers model selection, CMake CUDA configuration, correct CLI flags, and systemd user service setup.
---

## Trigger conditions
- User wants a local, zero-cost, GPU-accelerated speech-to-text HTTP endpoint
- Setting up whisper.cpp server with CUDA on a machine with NVIDIA drivers
- Persistent background transcription service (systemd user service)

## Core workflow
1. Clone and build with `GGML_CUDA=ON` + explicit `CUDAToolkit_ROOT` and `CMAKE_CUDA_COMPILER` when CUDA is installed via package manager (`/usr/bin/nvcc`).
2. Download models only via `./models/download-ggml-model.sh` using names that actually exist in the official repo (e.g. `medium.en-q5_0`, not `medium.en-q4_0`).
3. Use `--device 0` (or omit `-ng`) to enable GPU. `-ng` explicitly disables GPU.
4. Run as user-level systemd service (`~/.config/systemd/user/`) for persistence without root.
5. Verify with `whisper_backend_init_gpu` log line and GPU memory usage.

## Critical pitfalls
- `-ng` flag means "--no-gpu" — never use it when you want acceleration.
- Official repo only ships Q5_0 and Q8_0 for medium.en (no Q4_0).
- Package-manager CUDA (`/usr/bin/nvcc`) requires explicit `CUDAToolkit_ROOT=/usr` and `CMAKE_CUDA_COMPILER`.
- Rebuild after changing CMake CUDA flags; stale `CMakeCache.txt` causes silent CPU-only builds.
- New Blackwell GPUs (RTX 50-series) may need recent drivers + correct architecture (89 for Ada/Blackwell compatibility).

## Verification
After starting the service, check that the log does **not** contain "whisper_backend_init_gpu: no GPU found" and that memory usage exceeds pure-CPU expectations.