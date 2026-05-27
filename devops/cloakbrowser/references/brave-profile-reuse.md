# Brave Profile Reuse for CloakBrowser

When the user has a running Brave (or Chrome) session that is already authenticated to protected sites (NotebookLM, Cloudflare-protected dashboards, etc.), the reliable pattern is:

1. Copy the Brave `Default` profile to a temp directory (never reuse the live profile directly).
2. Launch via `launch_persistent_context` using the CloakBrowser binary + the copied profile.
3. This carries cookies, localStorage, and Google session tokens.

**Important**: Full profile copies are slow. Only do this when session reuse is required. For non-authenticated work, use the normal `launch()` pattern.

See also: network-error-workarounds.md for common `ERR_NETWORK_CHANGED` issues that appear during this flow.
