# Handling ERR_NETWORK_CHANGED with CloakBrowser

This error frequently appears when using `launch_persistent_context` with a copied Brave profile.

**Quick mitigations (in order of preference):**

1. Retry the `goto` once or twice — the error is often transient.
2. Add these launch args:
   ```python
   args=[
       "--no-sandbox",
       "--disable-features=NetworkService",
       "--disable-blink-features=AutomationControlled",
   ]
   ```
3. Reduce stealth pressure: try `humanize=False` on the first attempt.
4. Use a fresh temp profile instead of copying the full Brave profile.

This error does **not** mean CloakBrowser is broken — it is an interaction between the stealth binary, profile copy, and network stack.
