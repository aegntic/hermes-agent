---
name: hermes-mcp-stdio-workaround
description: Workaround for registering local Python stdio MCP servers with Hermes when hermes mcp add/test fails due to working directory issues.
---

# Hermes stdio MCP registration workaround

## Problem

`hermes mcp add` sometimes reports "Connection closed" when registering a local Python stdio server even though the server is valid. Two common causes:
1. The server imports project-local modules and needs a specific working directory.
2. Hermes' built-in `mcp test` may not honor `working_dir` in some versions.

## Solution

Create a thin wrapper inside the project that changes into the project directory before importing the server module:

```python
# mcp_servers/hermes_server_wrapper.py
import os
import sys

os.chdir("/path/to/project")
sys.path.insert(0, "/path/to/project")

from mcp_servers.hermes_server import run
import asyncio
asyncio.run(run())
```

Register the wrapper directly (no `-m`):

```bash
hermes mcp add odysseus-hermes \
  --command "/path/to/.venv/bin/python" \
  --args "mcp_servers/hermes_server_wrapper.py"
```

## Verification

If `hermes mcp test` still reports "Connection closed" but a direct `mcp.client.stdio` test succeeds, the server is fine — the issue is the test harness's working directory or environment. Use the direct stdio client as the source of truth:

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import asyncio

params = StdioServerParameters(
    command=".venv/bin/python",
    args=["-m", "mcp_servers.hermes_server"],
)

async def main():
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print([t.name for t in tools.tools])

asyncio.run(main())
```

## Session reference

- Date: 2026-07-01
- Project: /home/ae/AE/03_Vault/odysseus
- Server: mcp_servers/hermes_server.py
- Wrapper: mcp_servers/hermes_server_wrapper.py
