# Cloudflare Session Limits with CloakBrowser

## Problem
Cloudflare dashboard sessions **do not persist** when copying browser profiles to temp directories for CloakBrowser automation.

## Root Cause
- Cloudflare uses encrypted cookies (HttpOnly, Secure, SameSite=Strict) tied to the browser's encryption key
- Chrome/Brave encrypt cookies using OS keyring (DPAPI on Windows, Keychain on macOS, libsecret on Linux)
- When the profile is copied, the encryption key is not available → cookies fail to decrypt → session lost

## What Works / What Doesn't

| Method | Cloudflare Session | Google Session |
|--------|-------------------|----------------|
| Copy profile to temp dir | ❌ Lost | ✅ Preserved (Google cookies less strict) |
| Real profile (browser closed) | ✅ Works | ✅ Works |
| Real profile (browser open) | ❌ SingletonLock conflict | ❌ SingletonLock conflict |

## Google OAuth → Cloudflare Session Separation
When you log into Cloudflare via "Continue with Google":
1. Google OAuth completes → Google sets its cookies
2. Cloudflare creates **its own session token** (separate cookie jar)
3. The Cloudflare session cookie is what authenticates dashboard API calls
4. Copying the profile preserves step 1 but NOT step 2

## Practical Workaround
**Don't use browser automation for Cloudflare dashboard.** Use the Cloudflare API instead:

1. Create API Token at https://dash.cloudflare.com/profile/api-tokens
2. Required permissions for Email Routing:
   - Zone → Zone Settings → Read
   - Zone → DNS → Read
   - Account → Email Routing Addresses → Read
   - Account → Email Routing Rules → Read
3. Use wrangler OAuth token for Workers/Pages (different scope)
4. API Token for Email Routing/DNS/Zone settings (wrangler token lacks "Zone Settings: Read")

## When Browser Automation IS Needed
If you MUST use browser automation for Cloudflare:
- Kill ALL Chrome/Brave processes first: `pkill -9 brave chrome`
- Remove SingletonLock: `rm -f ~/.config/BraveSoftware/Brave-Browser/Default/SingletonLock`
- Launch directly against real profile (not copy)
- Accept that you may need to re-login manually each session

## Related References
- `references/brave-profile-reuse.md` — session transfer patterns
- `references/network-error-workarounds.md` — ERR_NETWORK_CHANGED handling