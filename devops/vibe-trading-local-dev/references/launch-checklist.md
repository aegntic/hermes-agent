# Vibe-Trading local launch checklist

Repo root: `/home/ae/AE/01_Laboratory/Vibe-Trading` (adjust if cloned elsewhere).

## One-shot (uv + bun)

```bash
cd /home/ae/AE/01_Laboratory/Vibe-Trading

# env (once)
cp -n agent/.env.example agent/.env
# set LANGCHAIN_PROVIDER=ollama + LANGCHAIN_MODEL_NAME + OLLAMA_BASE_URL if using local models

# python
uv venv .venv --python 3.13
# if `uv pip install -e .` fails on zigzag → see uv-python-install references/uv-schema-leaf-dep-bypass.md
uv pip install -e .

# frontend
(cd frontend && bun install)

# servers (Hermes: terminal background=true for each)
PYTHONPATH="$PWD/agent" .venv/bin/vibe-trading serve --host 127.0.0.1 --port 8899
# separate terminal/process:
cd frontend && VITE_API_URL=http://127.0.0.1:8899 bun run dev -- --host 127.0.0.1 --port 5899
```

## Ready when
```bash
curl -fsS http://127.0.0.1:8899/health
# → {"status":"healthy", ...}
curl -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:5899
# → 200
```

## URLs
- UI: http://127.0.0.1:5899
- API: http://127.0.0.1:8899
- Docs: http://127.0.0.1:8899/docs
