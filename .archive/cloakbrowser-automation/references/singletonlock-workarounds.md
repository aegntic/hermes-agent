# SingletonLock Workarounds (CloakBrowser + Brave/Chrome profile reuse)

## Problem
When launching CloakBrowser's stealth Chromium against a real Brave profile directory, Chromium's `ProcessSingleton` mechanism refuses to start if `SingletonLock` exists.

## Reliable Sequence
1. Kill all Chromium-family processes aggressively.
2. Remove the lock file.
3. Launch immediately (race condition is tight).

## Code Pattern
```python
import os
import subprocess
import time

brave_profile = "/home/ae/.config/BraveSoftware/Brave-Browser/Default"

# Kill anything holding the profile
subprocess.run(["pkill", "-f", "brave"], capture_output=True)
subprocess.run(["pkill", "-f", "chrome"], capture_output=True)
time.sleep(1.5)

lock = f"{brave_profile}/SingletonLock"
if os.path.exists(lock):
    os.remove(lock)
```

## Alternative (more reliable for automation)
Use a **minimal copied profile** (Cookies + Local Storage + Preferences) instead of the full live profile when full session reuse keeps failing. Navigation works; full auth state is the tradeoff.

## Known Good Flags
```python
args=[
    "--no-sandbox",
    "--disable-features=NetworkService,NetworkServiceInProcess",
    "--disable-blink-features=AutomationControlled",
]
```
