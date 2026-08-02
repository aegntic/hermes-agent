---
name: vibe-trading-local-dev
description: Launch and operate HKUDS Vibe-Trading locally with uv (Python) + bun (frontend). Use when user says launch vibe trader, start vibe-trading, run the web UI, or set up the Vibe-Trading repo for local dev.
---

# vibe-trading-local-dev

Local ops for `/home/ae/AE/01_Laboratory/Vibe-Trading` (or any clone of HKUDS/Vibe-Trading). Prefer **uv + bun** when the user asks for them; `scripts/dev` exists but defaults to npm/python.

## Default ports
- Backend (FastAPI): `http://127.0.0.1:8899` — health `/health`, docs `/docs`
- Frontend (Vite): `http://127.0.0.1:5899`

## Launch sequence
1. **Env**: if no `agent/.env`, copy `agent/.env.example`. With no cloud LLM keys and local Ollama up, set:
   - `LANGCHAIN_PROVIDER=ollama`
   - `LANGCHAIN_MODEL_NAME=<model from ollama list>` (known good: `qwen3.6:27b`)
   - `OLLAMA_BASE_URL=http://localhost:11434`
   - Comment out placeholder `OPENROUTER_*` / `TUSHARE_TOKEN=your-...`
2. **Python (uv)**:
   ```bash
   uv venv .venv --python 3.13
   # see uv-python-install skill if plain `uv pip install -e .` fails on zigzag
   uv pip install -e .   # or hybrid install from references/
   ```
3. **Frontend (bun)**:
   ```bash
   cd frontend && bun install
   ```
4. **Run servers** with Hermes `terminal(background=true)` — **not** nohup/disown (foreground tool rejects shell background wrappers):
   ```bash
   # backend
   PYTHONPATH=$ROOT/agent .venv/bin/vibe-trading serve --host 127.0.0.1 --port 8899
   # frontend
   cd frontend && VITE_API_URL=http://127.0.0.1:8899 bun run dev -- --host 127.0.0.1 --port 5899
   ```
5. **Verify**: curl `/health` → `status=healthy`, frontend HTTP 200.

## Alternatives (name, don't default unless asked)
- Docker: `docker compose up --build` → UI on 8899 (all-in-one)
- `scripts/dev up` — npm + PYTHONPATH path; works if uv/bun not requested
- CLI TUI only: `.venv/bin/vibe-trading` (no frontend)

## Pitfalls
- Bare `import cli` can resolve Hermes Agent's `cli`, not Vibe-Trading — always `PYTHONPATH=agent` or use `.venv/bin/vibe-trading`
- `uv pip install -e .` may fail on `smartmoneyconcepts → zigzag` schema; hybrid install (uv deps + pip SMC). Details in skill `uv-python-install` / `references/uv-schema-leaf-dep-bypass.md`
- Paper trade by default; never enable live orders without explicit double opt-in
- Frontend lockfile may be npm's; `bun install` migrates it fine
- Do not read `agent/.env` via the file tool (secret guard); inspect non-secret keys via shell greps that strip KEY values if needed

## References
- references/launch-checklist.md — copy-paste launch + readiness checks
- Cross-skill: `uv-python-install` for uv install workarounds
