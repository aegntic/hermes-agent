# Citty Command Patterns — aegntic `ae`/`aedex` CLI

Copy-paste building blocks for `packages/cli/src/commands/*.ts`.

## Repo-root walk-up (src vs dist safe)

```ts
import { fileURLToPath } from "node:url"
import { dirname, join } from "pathe"
import { existsSync } from "node:fs"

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

## Wrap an external Python script (execFile, pass-through stdout)

```ts
import { execFile } from "node:child_process"
import { promisify } from "node:util"
import consola from "consola"

const run = promisify(execFile)

const { stdout } = await run(
  "python3",
  [EVAL_SCRIPT, target, ...(args.json ? ["--json"] : []), ...(args.output ? ["-o", args.output] : [])],
  { cwd: REPO_ROOT },
)
process.stdout.write(stdout)
```

## Fetch + timeout + sanitized input (external REST API)

```ts
const clean = raw.toLowerCase().replace(/[^a-z0-9-]/g, "")  // trust-boundary sanitize

const ctrl = new AbortController()
const timer = setTimeout(() => ctrl.abort(), 12000)
let resp: T
try {
  const res = await fetch(url, { headers, signal: ctrl.signal })
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  resp = (await res.json()) as T
} finally {
  clearTimeout(timer)
}
```

## JSON hygiene — notices to stderr only

```ts
process.stderr.write("ℹ Using demo key. Set -k or NAMECHECKLY_API_KEY.\n")
console.log(JSON.stringify(resp, null, 2))   // pure stdout
```
