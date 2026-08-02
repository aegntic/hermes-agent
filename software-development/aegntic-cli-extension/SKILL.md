---
name: aegntic-cli-extension
description: >-
  Extend the aegntic `ae` / `aedex` CLI (citty-based, packages/cli). Use when
  adding a subcommand, wrapping an external Python script or REST API into a
  command, or integrating an agent skill / evaluation harness into the CLI.
  Triggers on "add a command to ae/aedex", "wrap X into the CLI", "integrate
  skill into aegntic cli", "ae namespace", "ae skills eval", or any request to
  expose tooling as a first-class `ae <verb>` subcommand.
---

# Aegntic CLI Extension

The product CLI is `@aegntic/aedex` (bins `ae` and `aedex`), a citty app at
`packages/cli`. Commands live in `packages/cli/src/commands/*.ts`, lazily
imported from `packages/cli/src/index.ts`. It is bundled with esbuild to a
single `dist/index.js` (NOT tracked by git — `dist/` is gitignored).

## Add a subcommand

1. Create `packages/cli/src/commands/<verb>.ts` exporting a `defineCommand({...})`
   with `meta.name`, `args`, and `async run({ args })`.
2. Register it in `index.ts` `subCommands`:
   ```ts
   <verb>: () => import("./commands/<verb>.js").then((m) => m.default),
   ```
   Note the `.js` extension even though the source is `.ts` (ESM/esbuild).
3. Build: `cd packages/cli && pnpm build`. Then exercise the built binary:
   `node dist/index.js <verb> --help`.

Reuse `getClient()` / `getResolvedConfig()` from `../lib/` for gateway
auth when the command talks to Aegntic's own API.

## Repo-root resolution (PITFALL — do not hard-code depth)

A command that needs to reach repo files (e.g. `tools/`, a bundled skill
dir) must NOT use `join(__dirname, "../../../..")` — that path is correct
only from `src/commands/`, but the command actually RUNS from `dist/`
(different nesting depth). Resolve by walking up until a marker file is
found:

```ts
import { existsSync } from "node:fs"
import { dirname, join } from "pathe"
function findRepoRoot(from: string): string {
  let dir = from
  for (let i = 0; i < 8; i++) {
    if (existsSync(join(dir, "tools", "skill-eval", "scripts", "evaluate_skill.py"))) return dir
    const parent = dirname(dir)
    if (parent === dir) break
    dir = parent
  }
  return process.cwd()
}
const REPO_ROOT = findRepoRoot(dirname(fileURLToPath(import.meta.url)))
```

Pick a marker that is stable and unique to the repo (a known file, not a dir
name that could exist elsewhere). Full snippet in `references/citty-command-patterns.md`.

## Wrap an external Python script

Use `child_process.execFile` (promisified). Pass args, set `cwd: REPO_ROOT`,
write the script's stdout straight through, surface errors via consola:

```ts
import { execFile } from "node:child_process"
import { promisify } from "node:util"
const run = promisify(execFile)
const { stdout } = await run("python3", [EVAL_SCRIPT, target, ...opts], { cwd: REPO_ROOT })
process.stdout.write(stdout)
```

This is how `ae skills eval` drives `tools/skill-eval/scripts/evaluate_skill.py`.

## Wrap an external REST API

Use the Node global `fetch` (Node ≥ 18, no dep). Always:
- `AbortController` + 12s timeout so a dead endpoint can't hang the CLI.
- Sanitize user input at the trust boundary (e.g. lowercase + strip non
  `[a-z0-9-]` for a brand-name lookup).
- Demo-key fallback via env: `process.env.NAMECHECKLY_API_KEY || DEMO_KEY`.

```ts
const ctrl = new AbortController()
const t = setTimeout(() => ctrl.abort(), 12000)
const res = await fetch(url, { headers, signal: ctrl.signal })
clearTimeout(t)
```

(See `ae namespace` for the Namecheckly integration.)

## JSON output hygiene (PITFALL)

Any `--json` flag must keep **stdout pure JSON**. `consola.info`/`warn`
write to stdout by default and will corrupt machine-readable output. Route
all notices to stderr:

```ts
process.stderr.write("ℹ Using demo key...\n")
// then console.log(JSON.stringify(payload, null, 2)) to stdout
```

Verify with `node dist/index.js <verb> --json 2>/dev/null | python3 -c "import json,sys; json.load(sys.stdin)"`.

## Verify before claiming done

`pnpm typecheck` + `pnpm build` are necessary but NOT sufficient. Then EXERCISE
the command for real: a live API call (not a mock) and/or the real wrapped
script, and confirm `--json` parses. A green build with an untested command is
an unfinished integration.

## Known pre-existing breakage (ignore)

`packages/cli/tests/config.test.ts` imports `../src/utils/config`, which does
not exist (config is at `lib/config.ts`/`lib/config.js`). It fails since
commit `a5cc276` and is unrelated to CLI-extension work — do not "fix" it as
part of your change.

## References

- `references/citty-command-patterns.md` — copy-paste snippets for repo-root
  walk-up, Python-script wrap, and fetch+timeout+stderr patterns.
