---
name: repo-bootstrap
description: Spin a nested project out into its own standalone git repo + GitHub remote, correctly excluding operator secrets. Use when a project lives inside a docs-index monorepo (root .gitignore = /* + selective un-ignores) and git rejects committing it, or the user says "make it its own repo" / "it needs its own repo".
argument-hint: "[project path]"
---
# Repo Bootstrap (detach from docs-index monorepo)

## Detect
Your tree is inside a repo whose root `.gitignore` is `/*` plus selective `!/…` un-ignores — a docs-only index where each project under it is its own repo. Confirm with `git check-ignore -v <project>/<file>`; if the parent is the ignore source, do NOT add un-ignore exceptions (that fights the index's design). Make the project standalone.

## Workflow
1. Detach from parent if a stray branch was created there: `cd <parent> && git checkout -q main && git branch -D <stray>`.
2. Init standalone: `cd <project> && rm -rf .git && git init -q && git checkout -b feat/<name>`.
3. Exclude secrets / operator-local BEFORE the first commit: `.env*`, `MEMORY.local.md`, `.gbrain-source`, machine-local config (`config.local.yaml`), `data/`, uploads. A public repo must never carry secrets or operator memory.
4. Write a big-picture README first (what it is, differentiator vs adjacent tools, run cmd + demo creds, dev workflow). Prospects and future agents read it.
5. Initial commit (scoped `git add -A` is safe once `.gitignore` covers secrets).
6. Create the GH repo + push: `gh repo create` has NO `--branch` flag — push `main` first, set default, then push the feature branch. Exact sequence in `references/bootstrap-standalone-repo.md`.
7. Continue per-unit commits, pushing the feature branch as you go.

## Pitfalls
- **Stale dev server during verification.** After editing route handlers, an earlier `bun run dev` may still hold the port and serve cached modules (Turbopack won't always hot-reload renamed/deleted routes), so smoke tests pass against OLD code. Before claiming verified, confirm the served JSON/HTML matches your new code; if not: `ss -ltnp | grep :<port>` → `kill -9 <pid>`, `rm -rf .next`, restart.
- **gh repo create default-branch mismatch.** It reads gh config, not your local branch. Always `git push -u origin main` then `gh repo edit <org>/<name> --default-branch main` before pushing the feature branch.

## References
- `references/bootstrap-standalone-repo.md` — full command sequence (detect, detach, init, secret-exclude, README-first, gh create + push ordering, stale-server fix).
