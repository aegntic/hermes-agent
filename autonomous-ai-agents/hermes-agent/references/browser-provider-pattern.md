# Creating a Local Browser Provider for Hermes Agent

Pattern for adding a new local browser engine as a `CloudBrowserProvider`.

## Architecture

```
Hermes agent loop → browser_navigate() → _get_cloud_provider()
  → YourProvider.create_session(task_id)
    → Launch browser locally (subprocess, Docker, Python API, etc.)
    → Discover CDP websocket URL via http://127.0.0.1:{port}/json/version
  → agent-browser --cdp <websocket_url> → accessibility snapshots
```

## Template

```python
# tools/browser_providers/your_provider.py
from tools.browser_providers.base import CloudBrowserProvider

class YourProvider(CloudBrowserProvider):
    def provider_name(self) -> str:
        return "YourEngine"

    def is_configured(self) -> bool:
        # Return True when the engine binary/Python package is available
        try:
            import your_engine
            return True
        except ImportError:
            return False

    def create_session(self, task_id: str) -> Dict[str, object]:
        # 1. Launch browser on a free port with --remote-debugging-port
        # 2. Poll http://127.0.0.1:{port}/json/version for webSocketDebuggerUrl
        # 3. Return session metadata
        return {
            "session_name": "unique_name",
            "bb_session_id": "unique_name",
            "cdp_url": "ws://127.0.0.1:{port}/devtools/browser/{uuid}",
            "features": {"local": True, ...},
        }

    def close_session(self, session_id: str) -> bool:
        # Kill browser process, clean up temp files
        return True

    def emergency_cleanup(self, session_id: str) -> None:
        self.close_session(session_id)
```

## Registration

In `tools/browser_tool.py`:

1. Import the provider
2. Add to `_PROVIDER_REGISTRY` dict
3. Optionally add to `_get_cloud_provider()` fallback chain

## Local-Backend Detection

Update `_is_local_mode()` and `_is_local_backend()` to return `True` when your provider is active:

```python
def _is_local_backend() -> bool:
    provider = _get_cloud_provider()
    if provider is None:
        return True
    return isinstance(provider, (PatchrightProvider, YourProvider))
```

This ensures SSRF checks are skipped (local browser already has full network access).

## CDP URL Discovery

The critical piece — poll Chromium's debug endpoint after launch:

```python
def _discover_cdp_url(port: int, timeout_s: float = 10) -> str:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            resp = requests.get(
                f"http://127.0.0.1:{port}/json/version", timeout=2
            )
            ws_url = resp.json().get("webSocketDebuggerUrl", "")
            if ws_url:
                return ws_url
        except Exception:
            pass
        time.sleep(0.3)
    raise RuntimeError(f"CDP discovery failed on port {port}")
```

## Pitfalls

- **Don't synthesize CDP URLs** — `f"ws://127.0.0.1:{port}/devtools/browser/{uuid}"` won't work. Always discover via `/json/version`.
- **Port collision** — maintain a global port counter, increment under a lock.
- **Session cleanup on crash** — register an `atexit` handler that calls `cleanup_all()`.
- **Cloudflare TLS** — if launching via Python `requests`, `verify=False` may not suffice. Use curl subprocess for DNS-bypassed endpoints.
- **agent-browser compatibility** — always pass `--cdp <url>` (not `--session`) when connecting to an external browser. `--session` creates a NEW local browser and ignores `--cdp`.
