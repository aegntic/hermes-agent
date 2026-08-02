---
name: odysseus
description: "Operate a local Odysseus instance: health, version, MCP bridge setup, and Hermes/Odysseus tool calls. Use when asked to manage, run, or integrate Odysseus."
metadata:
  hermes:
    tags: [odysseus, integration, mcp, fastapi]
---

# Odysseus

Lightweight integration surface over a running Odysseus server
at `http://127.0.0.1:7000`. The necessary prerequisites are
`python-dotenv` and `mcp`; both can be the venv.

Verified smoke commands:

```bash
source /home/ae/AE/03_Vault/odysseus/venv/bin/activate
python -m uvicorn app:app --host 127.0.0.1 --port 7000 &
curl -fsS http://127.0.0.1:7000/api/health
```

## Bridge verification

```bash
printf '%s\n' '{"method":"initialize","jsonrpc":"2.0","id":1}' '{"method":"tools/list","jsonrpc":"2.0","id":2}' '{"method":"tools/call","jsonrpc":"2.0","id":3,"params":{"name":"get_health","arguments":{}}}' | python3 /home/ae/AE/03_Vault/odysseus/scripts/odysseus-hermes-bridge.py
```

## Hermes-side MCP bridge

Run from `odysseus/scripts/odysseus-hermes-bridge.py`:

```bash
export ODYSSEUS_BASE_URL=http://127.0.0.1:7000
source /home/ae/AE/03_Vault/odysseus/venv/bin/activate
python3 /home/ae/AE/03_Vault/odysseus/scripts/odysseus-hermes-bridge.py
```

Try the manual probe:

```bash
printf '%s
' '{"method":"initialize","jsonrpc":"2.0","id":1}' \
'{"method":"tools/list","jsonrpc":"2.0","id":2}' \
'{"method":"tools/call","jsonrpc":"2.0","id":3,"params":{"name":"get_health","arguments":{}}}' \
| python3 /home/ae/AE/03_Vault/odysseus/scripts/odysseus-hermes-bridge.py
```

## Custom toolsets
Use `hermes tools enable NAME` if needed.
