# Session 2026-05-09: Production Launch E2E Audit

## Key Learnings

### 1. Always Load Design Skills Before Visual Work
When user says "elite design skills", "sleek and immaculate", "production-grade UI", or "clean layout":
- Load `frontend-design` or `impeccable` skill FIRST
- These skills define the visual standards for the project
- Without them, you produce generic AI aesthetics

### 2. Always Load QA Skills Before Testing
When user says "full e2e human user stress test":
- Load `dogfood` skill for exploratory QA patterns
- Systematically check every user flow, not just happy paths

### 3. Load sim-to-production Skill When Converting Sim Apps
When user says "remove sim data and demo sequences to make it production-ready":
- Load `sim-to-production` skill
- It covers the full pattern: wallet connection, live API, real data, phased rollout

### 4. Prerender Error Pattern
`Error occurred prerendering page "/"` with `ReferenceError: X is not defined` means an import was accidentally removed.
- Check the error for the exact undefined name
- Re-read the file's import section
- Add back the missing import
- Rebuild to verify

### 5. CSS/JS Chunk 500/404 After Rebuild
Browser caches old chunk references. After a rebuild:
- Hard refresh (Ctrl+Shift+R or Cmd+Shift+R)
- Verify with: `curl -s -o /dev/null -w "%{http_code}" "http://localhost:3000/_next/static/chunks/HASH.css"`

### 6. Cannot redefine property: ethereum
Browser extension conflict (MetaMask, Rainbow, etc. all injecting `window.ethereum`). Not fixable from app code. User should disable duplicate wallet extensions.

### 7. Analyze Button Should Work Without Pre-existing Data
When building "Analyze" features, don't require DB data that may not exist:
- Analyze live markets (from API) instead of wallets (from DB)
- This works out of the box for new users

### 8. Trade Execution Should Use Existing Hooks
Don't duplicate trade execution logic inline. Use the existing `usePolymarketTrading` hook which has the correct ABI, allowance checking, and error handling.

### 9. Onboarding Modal Should Be Fullscreen Blocking
An inline onboarding card above the dashboard still shows empty/broken panels below. Use a fullscreen modal (`fixed inset-0 z-50`) that blocks the dashboard until dismissed.

### 10. Port Freeing
`fuser -k 3000/tcp` is more reliable than `lsof -ti:3000 | xargs kill -9` for freeing ports. The `next-server` child process often survives the parent kill.
