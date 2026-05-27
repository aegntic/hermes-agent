---
name: paperclip-source-install
category: devops
description: Install and run Paperclip (paperclipai/paperclip) from source. Covers pnpm workspace build, CLI workarounds, embedded PostgreSQL setup, and local dev server startup.
triggers:
  - Install Paperclip from GitHub
  - Set up paperclipai/paperclip locally
  - Run Paperclip dev server
  - paperclip onboard
---

# Paperclip Source Install

Paperclip is a Node.js monorepo using pnpm workspaces. The built CLI bundle has module-resolution issues, so the working path is to run the CLI source via `tsx`.

## Prerequisites

- Node.js 20+ and pnpm
- `git`, `curl`

## Install Steps

```bash
git clone https://github.com/paperclipai/paperclip.git
cd paperclip
pnpm install
```

## Build

```bash
pnpm build
```

⚠ The UI storybook build may fail with a TypeScript error (`Type '(input: RequestInfo | URL, init?: RequestInit) => Promise<Response>' is not assignable to type 'typeof fetch'`). This does **not** block the server or the CLI — it only affects the UI storybook bundle. The server and shared packages build successfully before this error.

## CLI Entrypoint

Do **not** use `./cli/dist/index.js` — it fails with `ERR_MODULE_NOT_FOUND` for `postgres` at runtime.

Use the source entrypoint via `tsx`:

```bash
cd paperclip
pnpm exec tsx cli/src/index.ts <command>
```

Common commands:
- `pnpm exec tsx cli/src/index.ts onboard --yes` — quickstart setup
- `pnpm exec tsx cli/src/index.ts run` — start server
- `pnpm exec tsx cli/src/index.ts doctor` — health checks
- `pnpm exec tsx cli/src/index.ts configure` — edit settings

## Onboard / First Run

```bash
pnpm exec tsx cli/src/index.ts onboard --yes
```

This creates:
- `~/.paperclip/instances/default/config.json`
- `~/.paperclip/instances/default/.env` (with `PAPERCLIP_AGENT_JWT_SECRET`)
- `~/.paperclip/instances/default/secrets/master.key`
- Embedded PostgreSQL data dir at `~/.paperclip/instances/default/db`

Defaults: `local_trusted/private` mode, loopback bind, no LLM provider configured.

## Start Server

```bash
pnpm exec tsx cli/src/index.ts run
```

- Auto-detects port conflicts (3100 → 3101 automatically)
- Reuses an existing embedded PostgreSQL process if already running
- Serves API + UI from the same port
- Opens browser automatically

## Dev Server (from repo root)

Alternative for active development:

```bash
pnpm dev:server          # API only
pnpm dev:ui              # Vite dev server for UI
```

These run `tsx` under the hood and avoid the CLI bundle entirely.

## Verification

```bash
curl http://127.0.0.1:3100/api/health
# or 3101 if auto-detected
```

Expected: `{"status":"ok","version":"..."}`

## Launch Discipline for Agent Sessions

When the user asks to launch Paperclip, do the full start-and-verify loop instead of only giving commands:

1. Check whether Paperclip is already responding:
   ```bash
   curl -fsS http://localhost:3101/api/health || curl -fsS http://localhost:3100/api/health || true
   ```
2. Confirm the repo path. On this machine the working fork is usually `/home/ae/AE/paperclip`.
3. Start through the source CLI in a tracked background process:
   ```bash
   cd /home/ae/AE/paperclip
   ./cli/node_modules/.bin/tsx cli/src/index.ts run
   ```
4. Wait for startup output and verify HTTP health at `http://localhost:3101/api/health`.
5. List agents with the safe helper if available:
   ```bash
   /home/ae/paperclip-ops/scripts/paperclip-api-safe.py list-agents
   ```
6. Interpret plugin logs accurately: `readyPlugins: 0` / `registeredTools: 0` means the Paperclip server and adapters may be up, but external plugin tools are not loaded. Do not describe plugin-backed workflows as wired until plugins are registered.

In Hermes terminal sessions, use `terminal(background=true)` for the long-running server so the process is tracked and can be polled or killed later. Keep the returned process/session id in the response.

## Pitfalls

1. **Built CLI is broken** — `./cli/dist/index.js` fails at runtime. Always use `tsx cli/src/index.ts`.
2. **UI build failure** — `pnpm build` fails on storybook TypeScript error. This is harmless for server usage.
3. **Port 3100 in use** — The server auto-detects and uses 3101. Check with `lsof -i :3100`.
4. **No LLM configured by default** — Add a provider via the UI or `configure` before deploying agents.
5. **Old dev process lingers** — If a previous `pnpm dev:server` is running, kill it first:
   ```bash
   pkill -f "tsx.*dev-runner"
   pkill -f "tsx.*dev-service"
   ```
