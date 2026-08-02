---
name: vibe-trading-ops
description: Launch, serve, and drive Vibe-Trading (HKUDS) locally — uv+bun install path, FastAPI/Vite ports, Ollama defaults, and agent-controlled interactive CLI via tmux+nushell. Use when the user says launch/run/open vibe trader, vibe-trading chat/serve/dev, or wants a controllable trading CLI pane.
version: 1.0.0
---

# Vibe-Trading Ops

Repo: `Vibe-Trading` (cwd often `/home/ae/AE/01_Laboratory/Vibe-Trading`). PyPI name `vibe-trading-ai`; console scripts `vibe-trading`, `vibe-trading-mcp`.

## Prefer these tools (user)

1. **Python:** Astral **uv** (not bare pip)
2. **Frontend:** **bun** (not npm when both work)
3. **Shell for controlled chat:** **nushell** when user asks for nu

## One-time local install

```bash
cd /path/to/Vibe-Trading
uv venv .venv --python 3.13
# uv fails schema-validating zigzag (smartmoneyconcepts dep). Install everything else first:
python3 - <<'PY' > /tmp/vibe-deps.txt
import tomllib
from pathlib import Path
for d in tomllib.loads(Path('pyproject.toml').read_text())['project']['dependencies']:
    if not d.lower().startswith('smartmoneyconcepts'):
        print(d)
PY
uv pip install -r /tmp/vibe-deps.txt
uv pip install -e . --no-deps
uv pip install pip
.venv/bin/pip install 'smartmoneyconcepts>=0.0.1'   # classic pip tolerates zigzag
```

Frontend:
```bash
cd frontend && bun install
```

Env (no cloud key → use Ollama if local models exist):
```bash
cp -n agent/.env.example agent/.env
# set LANGCHAIN_PROVIDER=ollama, LANGCHAIN_MODEL_NAME=<local>, OLLAMA_BASE_URL=http://localhost:11434
# search order: ~/.vibe-trading/.env → agent/.env → $CWD/.env
```

## Launch stack

| Surface | Command | URL / notes |
|---------|---------|-------------|
| API | `PYTHONPATH=agent .venv/bin/vibe-trading serve --host 127.0.0.1 --port 8899` | http://127.0.0.1:8899/health |
| UI | `cd frontend && VITE_API_URL=http://127.0.0.1:8899 bun run dev -- --host 127.0.0.1 --port 5899` | http://127.0.0.1:5899 |
| Chat TUI | `PYTHONPATH=agent .venv/bin/vibe-trading chat` | interactive |
| One-shot | `... vibe-trading run -p "..."` | non-interactive |

`scripts/dev` exists but defaults to **npm**; prefer bun when user asked for bun/uv.

Background servers: `terminal(background=true)` — never `nohup`/`&` in foreground tool calls.

## Agent-controlled chat (tmux + nu)

Hermes TUI has **no native split pane**. For "open a pane I control and can read":

```bash
ROOT=/path/to/Vibe-Trading
tmux kill-session -t vibe-cli 2>/dev/null || true
tmux new-session -d -s vibe-cli -x 120 -y 40 -c "$ROOT" \
  nu --login -c "\$env.PYTHONPATH = '${ROOT}/agent'; \$env.TERM = 'xterm-256color'; cd '${ROOT}'; ^./.venv/bin/vibe-trading chat"
# optional visible window
setsid -f tilix --new-process -t "Vibe-Trading CLI" -w "$ROOT" -e "tmux attach-session -t vibe-cli"
```

### Drive + read (critical)

```bash
# TYPE then submit — literal send-keys only
tmux send-keys -t vibe-cli -l '/help'
tmux send-keys -t vibe-cli Enter
sleep 1
tmux capture-pane -t vibe-cli -p
```

**Never** use `tmux paste-buffer` / bracketed paste into this CLI. prompt_toolkit multi-line Enter balancing then fails to submit (text piles up on the `❯` line).

`vibe-trading` Enter rules (agent/cli/input.py): plain Enter submits on a *balanced* buffer; unbalanced → newline. Paste mode breaks that.

### Prefer detached control

Control while session is **detached** first to prove keys work; then attach Tilix for the user. Raw write to `#{pane_tty}` is unreliable for submit.

## Ports & safety

- Backend default **8899**, frontend **5899** (Vite)
- Paper/read-only by default; live trading needs explicit connector + double opt-in
- Empty `API_AUTH_KEY` = loopback-only

## Quick verify

```bash
curl -fsS http://127.0.0.1:8899/health
curl -fsS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:5899
tmux capture-pane -t vibe-cli -p | tail -20
```

## Support files

- `references/prompt-toolkit-tmux.md` — general prompt_toolkit TUI control pitfalls (also applies beyond Vibe-Trading)
- `references/install-uv-zigzag.md` — uv + smartmoneyconcepts/zigzag workaround detail
