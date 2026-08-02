# Brave Profile Reuse for CloakBrowser

When the user has a running Brave (or Chrome) session that is already authenticated to protected sites (NotebookLM, Cloudflare-protected dashboards, Google OAuth, etc.), the reliable pattern is:

**For Google OAuth / Cloudflare sessions: launch directly against the LIVE profile directory.**

1. Kill Brave completely (`pkill -f brave` + remove `SingletonLock`).
2. Launch via `launch_persistent_context` with `user_data_dir` pointing to the real `~/.config/BraveSoftware/Brave-Browser/Default`.
3. This preserves encrypted cookies (Google session tokens, Cloudflare session cookies) that **do not decrypt when the profile is copied**.

**Caveat (empirically observed 2026-07)**: the live-profile method works for
plaintext cookies and for cookies whose encryption is binary-agnostic, but
FAILS for cookies whose encryption is bound to native Brave's binary
keychain. Cloudflare session cookies (set via "Continue with Google" SSO)
fall in the failing category: the cookie is in the SQLite file, but
cloakbrowser's Chromium binary cannot decrypt it, so authenticated
navigation lands on `dash.cloudflare.com/login?redirect_uri=...`. When
this happens, **do not try to re-login inside cloakbrowser** — the new
session will not survive a future launch either. Switch to the **API token
path** (scoped token, `~/.env`, curl or `requests`). See
`encrypted-cookie-failure.md` for the diagnostic and the fallback pattern.

**For non-authenticated work or when live profile is locked:** copy the `Default` profile to a temp directory and launch against the copy. Only copy `Cookies`, `Local Storage`, `Session Storage`, and `Preferences` — full copies are slow.

**Key lesson from Gmail App Password automation**: Copying the Brave profile breaks encrypted cookies. Google OAuth login state and Cloudflare session tokens (created via "Continue with Google") are stored in encrypted cookies that fail to decrypt in a copied profile. Must launch against the live profile directory.

**However, even the live-profile method is not bulletproof** — see the
Caveat block above and `encrypted-cookie-failure.md` for the cases where
the cookie encryption is binary-bound and cloakbrowser still can't read
it. The API token path is the only fully reliable solution for
authenticated Cloudflare-style work.

```python
brave_profile = "/home/ae/.config/BraveSoftware/Brave-Browser/Default"
cloak_binary = "/home/ae/.cloakbrowser/chromium-146.0.7680.177.4/chrome"

# Remove SingletonLock first
lock = Path(brave_profile) / "SingletonLock"
if lock.exists():
    lock.unlink()

context = p.chromium.launch_persistent_context(
    user_data_dir=brave_profile,       # REAL profile, not a copy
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

See also: network-error-workarounds.md for common `ERR_NETWORK_CHANGED` issues that appear during this flow.
