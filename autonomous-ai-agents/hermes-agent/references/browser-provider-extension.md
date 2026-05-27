# Adding a Local Browser Provider to Hermes Agent

How to add a new browser engine that implements `CloudBrowserProvider` but runs
locally (no cloud API).  The provider launches a browser locally, discovers its
CDP endpoint, and exposes it so `agent-browser --cdp <url>` can connect.

## Pattern

1. Create `tools/browser_providers/<name>.py`
2. Subclass `CloudBrowserProvider` (from `browser_providers/base.py`)
3. Implement `is_configured()`, `create_session()`, `close_session()`,
   `emergency_cleanup()`
4. Register in `browser_tool.py` → `_PROVIDER_REGISTRY`
5. Update fallback priority in `_get_cloud_provider()`
6. Treat the provider as local in `_is_local_mode()` and `_is_local_backend()`

## CDP URL Discovery (Critical)

Agent-browser needs a real Chrome DevTools Protocol websocket URL.  Don't
synthesize one — the browser assigns the UUID.

```python
import requests, time

@staticmethod
def _discover_cdp_url(port: int, session_name: str, timeout_s: float = 10) -> str:
    """Poll Chromium's debug endpoint for the real CDP websocket URL."""
    deadline = time.time() + timeout_s
    last_error = None
    while time.time() < deadline:
        try:
            resp = requests.get(f"http://127.0.0.1:{port}/json/version", timeout=2)
            resp.raise_for_status()
            ws_url = resp.json().get("webSocketDebuggerUrl", "").strip()
            if ws_url:
                return ws_url
            last_error = "webSocketDebuggerUrl missing"
        except Exception as e:
            last_error = str(e)
        time.sleep(0.3)
    raise RuntimeError(
        f"CDP discovery failed on port {port} after {timeout_s}s: {last_error}"
    )
```

The browser must be launched with `--remote-debugging-port=<port>` for this
to work.  Patchright example:

```python
browser = pw.chromium.launch(
    headless=True,
    args=[f"--remote-debugging-port={port}", "--no-sandbox", ...]
)
cdp_url = _discover_cdp_url(port)
```

## Session Lifecycle

```python
def create_session(self, task_id: str) -> Dict[str, object]:
    return {
        "session_name": "my_session_abc123",   # unique ID
        "bb_session_id": "my_session_abc123",  # used by close/cleanup
        "cdp_url": "ws://127.0.0.1:9223/devtools/browser/<uuid>",
        "features": {"local": True, "stealth": True, ...},
    }

def close_session(self, session_id: str) -> bool:
    # Find by bb_session_id, tear down browser process
    return True

def emergency_cleanup(self, session_id: str) -> None:
    # Best-effort during SIGTERM/SIGINT — must not raise
    try: self.close_session(session_id)
    except: pass
```

## Local-Mode Awareness

Providers that run on localhost must be treated as local backends so SSRF
checks are skipped and path-based Chromium discovery works correctly.

```python
# In browser_tool.py, _is_local_mode() and _is_local_backend():
from tools.browser_providers.mypackage import MyProvider
def _is_local_mode() -> bool:
    provider = _get_cloud_provider()
    if provider is None:
        return True
    return isinstance(provider, MyProvider)
```

## Fallback Priority

When no `browser.cloud_provider` is explicitly set:

```python
def _get_cloud_provider():
    if _cached_cloud_provider is None:
        for ProviderClass in [PatchrightProvider, BrowserUseProvider,
                              BrowserbaseProvider]:
            p = ProviderClass()
            if p.is_configured():
                _cached_cloud_provider = p
                break
    return _cached_cloud_provider
```

## Testing

```bash
cd ~/.hermes/hermes-agent && source venv/bin/activate
python3 -c "
from tools.browser_providers.mypackage import MyProvider
p = MyProvider()
s = p.create_session('test')
print(s['cdp_url'])
p.close_session(s['bb_session_id'])
"
```
