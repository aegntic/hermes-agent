# Bootstrap a standalone project repo (docs-index monorepo case)

Use when a project lives inside a repo whose root `.gitignore` is `/*` with
selective `!/…` un-ignores (a docs-only index) and the project is NOT one
of the un-ignored paths. The project is meant to be its own git repo — do
not fight the parent gitignore with un-ignore exceptions.

## Detect
```
git check-ignore -v postiz/social-skills/src/lib/store.ts
# → .gitignore:5:/*   postiz/social-skills/src/lib/store.ts   (ignored by parent)
```
If a project dir is ignored by the parent index repo, make it standalone.

## Steps
1. Detach from parent if a stray branch was created there:
   ```
   cd <parent> && git checkout -q main && git branch -D <stray-branch>
   ```
2. Init the project as its own repo:
   ```
   cd <project> && rm -rf .git && git init -q && git checkout -b feat/<name>
   ```
3. Exclude operator-local / secret files in `.gitignore` BEFORE the first
   commit: `.env*`, `MEMORY.local.md`, `.gbrain-source`, machine-local config
   (`config.local.yaml`), `data/`, uploads. A public repo must never carry
   secrets or operator memory.
4. Write a **big-picture README** first: what the product IS, its
   differentiator vs adjacent tools, run command + demo creds, and the dev
   workflow (e.g. brainstorm→plan→work). Prospects and future agents read it.
5. Initial commit (scoped `git add -A` is safe once `.gitignore` covers
   secrets):
   ```
   git -c user.email=... -c user.name=... commit -q -m "feat(...): bootstrap + <first unit>"
   ```
6. Create the GH repo (public) and push. `gh repo create` has NO
   `--branch` flag; default branch comes from gh config, so push `main`
   first, set default, then push the feature branch:
   ```
   git branch main && git checkout -q main
   gh repo create <org>/<name> --public --source=. --description "..."
   git push -u origin main
   gh repo edit <org>/<name> --default-branch main
   git checkout -q feat/<name> && git push -u origin feat/<name>
   ```
7. Continue per-unit commits, pushing the feature branch as you go.

## Gotcha: stale dev server
After editing route handlers, an earlier `bun run dev` may still hold the port
and serve cached modules. Confirm the served JSON/HTML matches your new code;
if not: `ss -ltnp | grep :<port>` → `kill -9 <pid>`, `rm -rf .next`,
restart. Turbopack won't always hot-reload deleted/renamed route files.
