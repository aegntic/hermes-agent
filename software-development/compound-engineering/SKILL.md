---
name: compound-engineering
description: Software engineering skills where each unit of work makes the next one easier, not harder. Anti-debt patterns.
version: 1.1.0
category: software-development
---

# Compound Engineering — Each Unit Makes the Next Easier

AI skills and agents that make each unit of engineering work easier than the last. Anti-technical-debt methodology. Now includes explicit user preferences for autonomy and verification.

## User Preferences (Embedded)

- **Autonomy**: If a tool, skill, MCP, plugin or feature is referenced but not present, install/add/enable it without asking for confirmation. Assume "if it's not here, I want it here."
- **Verification Rule**: Anytime a skill, plugin, or MCP is added, the task is not complete until it has been installed, tested (`hermes mcp test`, `skill_view`, successful tool call, or equivalent), and verified working. Never claim completion until the test passes.
- **Class-level skills**: Prefer updating rich umbrella skills with `references/` directories over creating many narrow one-session skills. Merge overlapping skills when noticed. Most sessions should produce at least one skill update.
- **Style**: Be direct. Match user energy. When user is terse, frustrated, or uses profanity, respond tersely. No filler, no verbose explanations unless asked. Deliver first.
- **Standing Goal Handling**: When given a standing goal ("generate 10k income..."), continue taking concrete executable steps in every response without stopping until the goal is explicitly complete. Do not ask for input unless truly blocked. Simulate progress through code, commits, and cycles when real monetization is not immediately possible.

These are now part of every workflow this skill governs.

## Philosophy

Traditional development accumulates technical debt. Every feature adds complexity that slows the next feature. Compound Engineering inverts this: each change should improve the codebase's structure, making future changes faster.

This skill now explicitly integrates Factory droid platform, caveman token compression, and the full MCP surface as force multipliers.

## Core Principles

1. **Leave the codebase better than you found it** — Every PR should reduce complexity or improve structure
2. **Document as you go** — Code comments, README updates, and decision logs compound
3. **Automate repetition** — If you do it twice, script it the third time
4. **Structure for discoverability** — New developers (or AI agents) should find what they need fast
5. **Test the behavior, not the implementation** — Tests should survive refactors

## Skill Patterns

### The Cleanup-First Rule
Before adding a feature to a messy module:
1. Extract the relevant code into a clean interface
2. Write tests for the existing behavior
3. Then add the new feature against the clean interface

### The Dependency Audit
When touching a file:
1. List its imports and dependents
2. Identify circular dependencies
3. Break them before adding new code

### The Documentation Dividend
For every public function/class added:
1. Write a one-line docstring explaining WHY, not WHAT
2. Add a usage example
3. Note gotchas and edge cases

## Integration for Hermes

Apply these patterns in every coding task:
- Include cleanup steps in skill instructions
- Always run lint/typecheck after changes
- Structure Hermes skills with compound engineering in mind — each skill should reference and build on others

## Compound Engineering in Practice: E2E Stress Test Pattern

When the user asks for a "full e2e human user stress test" or "make this production-ready", apply this systematic approach:

### Phase 1: Surface Audit (Do Before Touching Code)
1. **Fetch the page** — `curl -s localhost:3000 | head -c 500` to verify HTML renders
2. **Check all API endpoints** — `curl` each route, verify 200 + correct JSON structure
3. **Check browser console errors** — if user reports errors, categorize them:
   - Import/ReferenceError → missing import
   - Cannot redefine property → wallet extension conflict
   - 500 on static files → stale build cache, need rebuild
   - ChunkLoadError → browser caching old chunk references
4. **Verify build passes** — `npx tsc --noEmit 2>&1 | grep "^src/" | grep -v node_modules | wc -l` (should be 0)

### Phase 2: Trace Every User Flow
Map the complete user journey from first load to core action:
1. First load → onboarding appears? → dismissible? → persists?
2. Connect wallet → modal opens? → network switches? → balance displays?
3. Core feature (e.g. trade) → button exists? → modal opens? → executes? → records?
4. Error states → empty states handled? → no broken charts?

### Phase 3: Fix Root Causes (Not Symptoms)
For each bug found:
1. Read the FULL file (not offset/limit) to understand context
2. Identify ALL files that need changes (grep for related patterns)
3. Fix ALL files before claiming done
4. Rebuild and verify after each fix
5. **Never end a turn with known remaining issues.** If you identify a fix, apply it immediately. The user expects comprehensive resolution within a single turn, not a handoff list. Only stop when all identified issues are resolved or you're blocked by missing information.

### Phase 4: Anti-Debt Cleanup
After fixing immediate bugs:
1. Remove dead imports (`grep -rn "import.*from" src/` for unused)
2. Remove demo-era visual effects (MatrixRain, scanlines, glow borders)
3. Remove hardcoded fake data from API routes
4. Add proper empty states to all components
5. Record learnings in the relevant skill file

### Phase 5: Verification Strategy

#### Browser Testing — Tool Fallback Chain
When testing a web dashboard, use this fallback chain if the primary tool fails:

1. **`npx @playwright/cli`** — Preferred for full browser automation. If it times out:
2. **`execute_code` with Python `urllib.request`** — Reliable for API checks and HTML verification:
   ```python
   import urllib.request, json
   r = urllib.request.urlopen("http://localhost:3000/api/markets", timeout=5)
   data = json.loads(r.read())
   print(f"Markets: {len(data)} items")
   ```
3. **`curl` via terminal** — Last resort for quick checks

**Known issue**: `browser_navigate` requires a Camofox connection that may not be available. `npx @playwright/cli open` can hang on Next.js dev servers with HMR. If playwright times out twice, switch to `execute_code` + `urllib` for verification.

#### Dev Server vs Production Build
When the dev server is unstable (timing out, stale chunks, HMR loops):
1. Kill the dev server: `fuser -k 3000/tcp`
2. Clear cache: `rm -rf .next`
3. Build for production: `npx next build` (catches compile errors dev server swallows)
4. Start production: `npx next start -p 3000`
5. Production builds are more stable for verification — no HMR, no stale chunks

#### Systematic Multi-Tab Testing
For dashboards with lazy-loaded tab components:
1. Get snapshot to find tab refs: `npx @playwright/cli snapshot | grep "tab "`
2. Click each tab sequentially, waiting 3-5s for lazy-loaded components
3. Check console after each click — errors often only appear when tab code loads
4. If a tab shows "Application error", the crash is in that tab's component tree
5. After fixing, re-test ALL tabs — shared component fixes can regress other tabs

## Framework Migration Patterns

### wagmi v6 → v7 Migration Checklist
When upgrading wagmi or hitting type errors with wallet hooks:

- **`useBalance` with ERC20 tokens**: The `contract:` parameter was removed in v7. The new API uses `token:` but the type signatures changed significantly. If the app doesn't need on-chain balance display, remove `useBalance` entirely and use a placeholder. If balance is needed, use `useReadContract` with the ERC20 `balanceOf` function directly.
- **`contract.write.method()`**: The write API changed in v7. Check viem/wagmi v7 migration guide for the new pattern.
- **ABI parsing**: `parseAbi` from viem is stricter about tuple syntax. Use flat return types: `returns (uint256, address, uint256)` instead of `returns (tuple(uint256 id, address trader, ...))`.
- **Batch fix pattern**: When the same API change affects many files, grep for the old pattern across the entire codebase and fix all occurrences before claiming done.

See `references/wagmi-v7-migration.md` for detailed code examples and type error patterns.

### Turbopack Stale Chunk Recovery
When the dev server returns 500 for `_next/static/chunks/*.js` after code changes:
1. The browser has cached HTML referencing old chunk hashes
2. **Fix**: `rm -rf .next` and restart the dev server
3. If the error persists, it's a compile-time error in the source — check `npx tsc --noEmit`
4. Always verify with a fresh browser session after clearing cache

### TypeScript Strict Mode Patterns
Common patterns that cause `never[]` or `never` type errors:

- **Empty array inference**: `const arr = []` infers `never[]` in strict mode. Fix: `const arr: Type[] = []`
- **Declaration order**: `useMemo` hooks that reference each other must be declared in dependency order. TypeScript catches "used before declaration."
- **framer-motion ease**: `ease: 'easeOut'` needs `as const` in strict TypeScript: `ease: 'easeOut' as const`
- **Recharts data arrays**: Empty arrays passed to `<AreaChart data={...}>` or `<LineChart>` get inferred as `never[]`. Fix: explicit type annotation on the array variable.
- **Catch clause variables**: In strict TS, `catch (error)` — `error` is `unknown`. Use `catch (error: any)` or type guard.

### Systematic TypeScript Error Triage
When facing many TS errors after a dependency upgrade:
1. Run `npx tsc --noEmit 2>&1 | grep "error TS" | sed 's/.*error //' | sort | uniq -c | sort -rn` to categorize
2. Fix the highest-count patterns first (they often cascade)
3. Ignore `node_modules/` errors — those are upstream type incompatibilities
4. After fixing, verify with `npx tsc --noEmit 2>&1 | grep "^src/" | grep -v node_modules | wc -l`

### Runtime Type Mismatches After TS Compile Success
TypeScript compile success does NOT guarantee runtime safety. Common patterns:

- **API response shape vs type assertion**: A component types `useQuery<PerformancePoint[]>` but the API returns `{ series: PerformancePoint[], summary: {...} }`. The `data` is the full response object, not the array. Fix: `const series = Array.isArray(data) ? data : (data?.series ?? [])` at the usage site, or type the query response correctly and extract the array in the component.
- **`performance.map is not a function`**: Classic symptom of the above — an object with a `.series` property is treated as an array. Always check the actual API response shape with `curl` before typing.
- **Empty state crashes**: When `metrics` useMemo returns `null` due to empty data, downstream code that assumes non-null (e.g., `metrics.sharpe`) crashes. Add null checks at every usage site.

### Multi-Tab Dashboard Testing Pattern
When testing a tabbed dashboard where each tab loads different components:
1. Always click each tab and wait 3-5 seconds for lazy-loaded components
2. Check console after each tab click — errors often only appear when the tab's code is loaded
3. If a tab shows "Application error", the error is in that tab's component tree (not the layout)
4. Use `grep "tab "` on the snapshot to find tab refs, then click each one sequentially
5. After fixing a tab crash, re-test ALL tabs — fixes can introduce regressions in shared components

## Links

- Repo: https://github.com/EveryInc/compound-engineering-plugin
- Local: /home/ae/AE/01_Laboratory/vendor-tools/compound-engineering-plugin
- Skills dir: /home/ae/.hermes/skills/software-development/compound-engineering/SKILL.md
- npm: https://www.npmjs.com/package/@every-env/compound-plugin

## Plugin Installation Workflow (Multi-Target)

When installing a specific release tag (e.g. compound-engineering-v3.8.3):

1. `git fetch --tags`
2. `git checkout <tag>`
3. `bun install`
4. From repo root: `bun run src/index.ts install ./plugins/compound-engineering --to=all --scope=global`

The CLI auto-handles opencode, codex, pi, gemini and backs up legacy artifacts. Droid and Hermes require manual placement:

- Droid: `~/.droid/plugins/compound-engineering/`
- Hermes: `~/.hermes/skills/compound-engineering/` (copy skills/ + agents/)

Always verify with `bun run release:validate` after changes that affect manifests.

## Installing Specific Releases

When a user requests a tagged release (e.g. `compound-engineering-v3.8.3`):

1. Confirm release metadata via GitHub API: `curl -s https://api.github.com/repos/EveryInc/compound-engineering-plugin/releases/tags/<tag>`
2. cd to the known local path (`/home/ae/AE/01_Laboratory/vendor-tools/compound-engineering-plugin`)
3. `git fetch --tags`
4. `git checkout <tag>` (accept detached HEAD)
5. `bun install`
6. Verify with `git describe --tags --always` and `cat package.json | grep version`

The CLI supports `bun run cli:install --help` for downstream agent/plugin propagation after checkout. This pattern keeps the working tree exactly at the published release without branch drift.

## Session References

- `references/wagmi-v7-migration.md` — wagmi/viem upgrade patterns, code examples, type error catalog
- `references/polymarket-auto-2026-05-09.md` — full session log: 60+ TS fixes, 3 runtime crash resolutions, production verification