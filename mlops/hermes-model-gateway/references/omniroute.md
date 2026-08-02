# OmniRoute — verified specifics

Verified 2026-07-24 against the globally-installed npm package. Source of
record if anything drifts: re-run `npm view omniroute` and inspect
`<global>/lib/node_modules/omniroute/.env` + `src/mitm/_internal/forwardTarget.cjs`.

## Identity (is it the right one?)
- npm pkg `omniroute` == GitHub `diegosouzapw/OmniRoute` (package `repository`
  field points there; `gh search repos omniroute` top hit is the same repo,
  described as "Works with Claude Code, Codex, Cursor, OpenCode, Cline &
  Copilot").
- It is NOT a "Claude Code-only" tool — it's a full web-app AI gateway with a
  Next.js dashboard + OpenAI-compatible API. So the global `omniroute` CLI
  install is correct; no separate gh clone needed.

## Install / run
- `npm install -g omniroute` → bin at `~/.npm-global/bin/omniroute`.
- `omniroute` (or `omniroute --help`) starts the server + dashboard.
- Default single port: **20128** (from `.env` `PORT=20128`, `src/lib/runtime/ports.ts`).
- `.env` lives at `<global>/lib/node_modules/omniroute/.env`.

## Endpoint (what Hermes connects to)
- OpenAI-compatible: `http://127.0.0.1:20128/v1/chat/completions`
  (confirmed `CHAT_PATH = "/v1/chat/completions"` in `src/mitm/_internal/forwardTarget.cjs`).
- Hermes `model.base_url` = `http://127.0.0.1:20128/v1` (Hermes appends the rest).

## First-run gotcha
- Needs an admin password / API key provisioned in the OmniRoute **UI** before
  it serves requests. The `.env` loads from the install dir; until you've gone
  through setup in the dashboard, the endpoint may reject calls. This was NOT
  exercised this session — provisioning is the open step before the verify
  recipe in SKILL.md will succeed.

## What does NOT integrate into Hermes
- `omniroute`'s own CLI subcommands are admin/management only:
  `memory`, `skills`, `audit`, `oauth`, `login`, `cloud`, `eval`, ...
- Hermes uses only the inference endpoint. It does not get OmniRoute's skill
  store, memory, or audit features. Do not imply otherwise.

## Lazier alternative
- If the user wants multi-provider routing without running a server, just set
  `OPENROUTER_API_KEY` in Hermes — native provider, zero process. OmniRoute
  only pays off for its free-tier aggregation + RTK/Caveman compression +
  auto-fallback mesh.
