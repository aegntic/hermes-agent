# Multi-Wallet Ethereum Proxy Pattern

## Problem

When multiple browser wallet extensions (MetaMask, Rainbow, Coinbase Wallet, etc.) are installed, each tries to inject `window.ethereum`. The second extension to load throws:

```
Uncaught TypeError: Cannot redefine property: ethereum
```

This breaks the entire app.

## Solution: Proxy Script

Inject in `<head>` of `layout.tsx`:

```javascript
(function(){
  var providers = [];
  var primary = window.ethereum;
  if (primary) providers.push(primary);
  Object.defineProperty(window, 'ethereum', {
    configurable: true, enumerable: true,
    get: function() { return providers.length > 0 ? providers[0] : primary || undefined; },
    set: function(value) {
      if (value && typeof value === 'object' && !providers.includes(value)) providers.push(value);
      if (!primary) primary = value;
    }
  });
  if (primary) window.dispatchEvent(new Event('ethereum#initialized'));
})();
```

## Error Boundary

Create `src/components/WalletErrorBoundary.tsx` — catches `Cannot redefine property: ethereum` errors, shows user-friendly message with Retry button. Wrap app in `layout.tsx`:

```tsx
<WalletErrorBoundary>
  <Providers>{children}</Providers>
</WalletErrorBoundary>
```

## Key Lesson

**Never dismiss browser-level conflicts as "not our problem."** Users commonly have 2+ wallet extensions. Prevent the conflict (proxy script), catch failures gracefully (error boundary), communicate clearly (helpful error message).
