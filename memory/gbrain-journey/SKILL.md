---
name: gbrain-journey
description: Wire a web/app "/journey" (or memory-graph) view to the agent's gbrain memory store, governed by Cognitive OS v3 memory hygiene — always-connected working memory with intelligent isolation (scope tagging, forgetting-curve confidence, secret redaction).
---

# gbrain journey — memory store → app view, COS v3-governed

Use when the user wants to surface "what the agent has learned" — a `/journey` page, a learning graph, a memory timeline — inside an app or site, pulling from the Hermes/gbrain memory store and respecting Cognitive OS v3 (`/home/ae/AE/AGENTS.md`, §3 Agentic Memory Stack).

## Why this is a class, not a one-off
The request "connect this to gbrain / Cognitive OS, always-connected but intelligent about isolation" recurs. The pattern: read the memory graph, then apply the protocol's hygiene server-side so working memory stays live but never leaks, rots, or exposes secrets.

## Source of truth (the graph)
gbrain's MCP is often **parked** in this environment (Connection closed). The memory it would serve is the same store the Hermes graph builder reads directly:

```bash
PYTHONPATH=/home/ae/.hermes/hermes-agent HERMES_HOME=/home/ae/.hermes \
  python3 -c "from agent.learning_graph import build_learning_graph; print(json.dumps(build_learning_graph()))"
```

Returns `{ nodes: [...], edges: [...], clusters: [...], memory: [...], stats: {...} }`.
- nodes: learned skills (kind `skill`) + memory chunks from MEMORY.md/USER.md (kind `memory`), each with `timestamp`, `category`, `useCount`.
- Reference impl: Social Skills `/api/journey` + `/journey` (Next.js). 139 nodes / 100 edges / 22 memory cards in this env.

**Never call the parked gbrain MCP for this. Shell out to the builder** — same data, no connection dance.

## COS v3 hygiene — apply server-side, not in the client
Layer these on the raw graph before it leaves the server (COS §3.3 / §3.4):

1. **Scope tagging** — every node gets `scope: global | project | base`.
   - Cross-project context is NEVER merged (COS 3.3 cross-project isolation).
   - **Project scope is REAL, not deferred.** Implement a repo-local store so `project` populates today:
     - `MEMORY.local.md` in the repo root, chunks split on `\n§\n`, each → a `project` node (`category: "project"`, `source: "project"`).
     - `.gbrain-source` in the repo root holds the canonical per-repo slug (e.g. `gstack-social-skills`) — this is the exact marker `gbrain sync --repo <path>` uses, so when the gbrain MCP returns it syncs from the SAME file with zero rewrite.
     - `.gitignore` `MEMORY.local.md` (local/secret-bearing); commit `.gbrain-source`.
   - Merge global (builder) + project (`MEMORY.local.md`) nodes through ONE `applyHygiene()` pipeline so `scope` is the only differentiator — isolation can't silently break. Verified: 140 global + 6 project, 0 id overlap.
   - ponytail: don't leave "when gbrain comes back, point PY_PATH here" placeholders — the user treats that as a punt. Build the file-backed store now.
2. **Forgetting curve** — `confidence = max(0.05, exp(-ageDays/30))`, `ageDays = (now - timestamp)/86400`.
   - Timeline node opacity = confidence. `archived = confidence < 0.3` (kept, not deleted — COS 3.4).
3. **Privacy boundary** — redact credential-shaped labels server-side:
   regex `/(api[_-]?key|token|secret|password|bearer|sk-[a-z0-9]{8,}|AKIA[0-9A-Z]{16})/i` → `"[redacted — contains credential pattern]"`.
   COS 3.3: never store secrets in any memory layer; same for what you *render*.
4. **Server-side fetch, `no-store`** — the page fetches its own `/api/journey`; raw (pre-redaction) memory text never reaches the client.

## Minimal implementation (Next.js pattern)
- `src/app/api/journey/route.ts`: `execFile` python3 with `PYTHONPATH`/`HERMES_HOME` set, `timeout: 20000`. Map nodes → add `scope`/`confidence`/`archived`/`redacted`. Fallback to empty graph on failure (don't hard-fail the page).
- `src/app/journey/page.tsx`: server component fetches the API (`cache: "no-store"`), renders SVG timeline (opacity = confidence), cluster bars, recent-signals cards (scope chip + confidence), and a COS v3 policy note. `noindex` (personal memory view).
- Add a runnable check: assert `nodes>0`, `source=="gbrain-memory"`, at least one `memory` node.

## Pitfalls
- Trusting the gbrain MCP when it's parked → just hangs. Use the builder.
- Rendering memory in the client (redaction bypass, secret leak). Do it server-side.
- Treating `global` as the only scope → implement the `MEMORY.local.md` + `.gbrain-source` store up front (above) so `project` populates for real. Don't wait for gbrain MCP.
- Leaving "when gbrain comes back this will work" placeholders — the user reads that as a punt and will say "fix". Build the file-backed fallback now.

## Related
- `reference-site-rebuild` → `references/social-skills-recipe.md` (full Social Skills `/journey` recipe, incl. COS v3 layer).
- Cognitive OS v3: `/home/ae/AE/AGENTS.md` §3 (Agentic Memory Stack), §0 (Prime Directive).
