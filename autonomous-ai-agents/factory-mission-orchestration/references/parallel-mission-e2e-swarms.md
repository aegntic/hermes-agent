# Parallel mission e2e swarms (Hermes takeover)

Use when a Factory mission is multi-module (Android + Workers + Kotlin core) and the user asks to finish e2e with swarms / compound engineering.

## Partition by module (not by milestone id alone)

| Agent | Paths | Typical features |
|-------|--------|------------------|
| Android | `…/android-app/**` | m0-android-app, m1-android-persona, m2-approval-ui |
| Backend | `…/workers-backend/**` | m0-backend-api (if incomplete), m2-deposit-api |
| Core | `…/core/**` | m0-core-safety-inference, m1-persona-timing-memory, m2-deposit-flow, m3-hardening tests |

Never two agents on the same tree. Serialize features that share a package inside one agent.

## Prompt contract (every leaf)

1. Absolute repo path + branch
2. ONLY touch list (glob)
3. Explicit forbid: unrelated dirty deletes, other modules
4. Mission skill steps + verify commands
5. Commit message + `--author` if user required a specific author
6. `git push origin HEAD` only when user asked
7. Return: summary, test counts, SHA, push result

## Parent after batch

1. `git log --oneline -N` — confirm all SHAs landed (agents may push in any order)
2. Re-read any parent-read files agents may have touched
3. Combined gates: contracts + core + android unit + vitest
4. Parent owns cross-module glue (e.g. approval UI wiring BackendClient revision CAS)

## Kotlin JUnit gate

Suspend tests: **block body** with `runBlocking`, not expression-body `= runBlocking`. Expression form returns non-Unit and JUnit 5 **silently skips** the test.

## Dirty tree

Path-scoped `git add` only. Unrelated deleted trees (legacy renames) must not ride commits.

## Workers Vitest + D1

If flaking on `.sqlite-shm`, prefer sequential file run + `d1Persist: false` / isolatedStorage off when that already exists in project vitest config.
