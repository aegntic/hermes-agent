# Onboarding Modal Pattern for Web3 Dashboards

## Problem
New users arrive at a Web3 dashboard without a wallet connected. The dashboard shows empty charts, empty leaderboards, broken analytics, and a performance chart with a single point. An inline GettingStarted card above the dashboard doesn't help -- users see both the onboarding AND the broken panels.

## Solution: Fullscreen Blocking Modal

The onboarding should be a fixed inset-0 z-50 modal that completely covers the dashboard until dismissed.

### Key Implementation Details

1. z-50 -- Above all dashboard content (header is z-50, modal must match or exceed)
2. bg-[#0a0e17]/95 backdrop-blur-sm -- Near-opaque dark background that dims the dashboard
3. localStorage persistence -- Once dismissed, returning users skip onboarding
4. onDismiss callback -- Parent component can track onboarding state
5. isConnected badge -- Shows "Wallet connected" if user connects while modal is open

### Common Pitfalls

- Don't use inline cards -- They don't block the broken dashboard below
- Don't forget localStorage -- Users will be annoyed if they see it every refresh
- Don't forget the dismiss X button -- Some users want to skip immediately
- Don't show technical steps -- "Connect Wallet" not "Install MetaMask extension"
