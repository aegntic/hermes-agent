---
name: cloakbrowser
description: Mandatory rules and patterns for all browser automation in this environment. All Hermes browser activity must exclusively use CloakBrowser.
---

# CloakBrowser Usage Policy

**Hard rule**: Every browser automation task MUST use CloakBrowser. Never use the built-in `browser_*` tools or raw Playwright `chromium.launch()`.

## Launch Pattern

```python
from cloakbrowser import launch

browser = launch(
    headless=False,           # or True for production
    humanize=True,            # recommended for anti-detection
    human_preset="default"    # or "careful"
)
page = browser.new_page()
```

## Reusing Existing Sessions (Brave / Chrome profiles)

**Preferred method**: When Brave is closed, launch directly against the real profile directory (no copy). This preserves login state most reliably.

```python
brave_profile = "/home/ae/.config/BraveSoftware/Brave-Browser/Default"
cloak_binary = "/home/ae/.cloakbrowser/chromium-146.0.7680.177.4/chrome"

context = p.chromium.launch_persistent_context(
    user_data_dir=brave_profile,           # real profile, not a copy
    executable_path=cloak_binary,
    headless=False,
    args=[
        "--no-sandbox",
        "--disable-features=NetworkService,NetworkServiceInProcess",
        "--disable-blink-features=AutomationControlled",
        "--disable-background-networking",
    ],
)
```

**Fallback**: If the real profile is locked or causes issues, fall back to a minimal copy of only `Cookies`, `Local Storage`, `Session Storage`, and `Preferences`.

## Common Pitfalls

- `ERR_NETWORK_CHANGED` during `goto` — transient on some networks. Implement 3–4 retries with short delays. Adding `--disable-features=NetworkService,NetworkServiceInProcess` and `--disable-background-networking` reduces occurrence.
- Full profile copies are slow and heavy. Only copy when session reuse is required.
- Always kill the source browser (Brave/Chrome) before launching against its profile.
- The user has explicitly mandated that **all** browser activity must go through CloakBrowser. Never fall back to built-in browser tools.

## User Mandate

"All Hermes browser activity should ONLY use cloakbrowser --global". This rule takes absolute precedence.

## References

- `references/brave-profile-reuse.md` — detailed Brave → CloakBrowser session transfer patterns
- `references/network-error-workarounds.md` — handling ERR_NETWORK_CHANGED and similar

This skill takes precedence over any other browser-related instructions.
