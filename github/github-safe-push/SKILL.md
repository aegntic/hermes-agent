---
name: github-safe-push
description: Safely add files to an existing GitHub repository without destroying existing content. Pre-push verification, recovery from accidental destructive pushes, and force-push safety.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [GitHub, Git, Safety, Push, Repository, Destructive-Operations]
    related_skills: [github-auth, github-repo-management]
---

# Safe Push to Existing GitHub Repositories

A checklist to prevent accidentally destroying existing repo content when pushing new files.

## The Golden Rule

**Never initialize a fresh local repo and push it to an existing remote.** This replaces all remote content with your local files.

## Pre-Push Safety Checklist

```bash
# 1. Check if the remote repo already exists
gh repo view owner/repo-name 2>/dev/null || \
  curl -s -o /dev/null -w "%{http_code}" \
    -H "Authorization: token <TOKEN>" \
    https://api.github.com/repos/owner/repo-name

# 2. If it exists, FETCH it before adding your files
git remote add origin <REMOTE_URL>
git fetch origin

# 3. Inspect what you're about to change
git diff --stat origin/main..HEAD   # new / modified / deleted files
git log --oneline origin/main..HEAD # commits being pushed
```

## Correct: Adding Content to an Existing Repo

```bash
# Fetch the existing repo first
git fetch origin

# Reset to remote state while keeping your files staged
git reset --soft origin/main

# Move your new files into a subdirectory
mkdir -p design-systems/my-new-thing
mv my-files/* design-systems/my-new-thing/

# Stage, verify, commit, push
git add design-systems/
git status --short   # double-check nothing else changed
git commit -m "Add my-new-thing"
git push origin main
```

## Wrong: The Destructive Pattern

```bash
# NEVER do this to an existing repo
git init
git add .
git commit -m "Initial commit"
git remote add origin <EXISTING_REPO_URL>
git push -u origin main
# ^^^ DESTROYS everything already on the remote ^^^
```

## Recovery: Restoring Deleted Content

If a destructive push already happened, the old content is still in the remote's git history.

```bash
# Clone the repo (even if it looks empty/broken)
git clone <REMOTE_URL>
cd repo-name

# Find the commit hash from BEFORE the destructive push
git log --oneline --all -20

# Restore files from that commit
git checkout <HASH_BEFORE_DESTRUCTION> -- .
git add -A
git commit -m "Restore content from before destructive push"
git push origin main
```

## Force Push Safety

```bash
# SAFE: aborts if remote has new commits you haven't seen
git push --force-with-lease origin main

# DANGEROUS: overwrites unconditionally
git push --force origin main
```

## Workflow Scope Gotcha

If push is rejected because of `.github/workflows/` files, your token lacks `workflow` scope. Either:

1. Temporarily exclude workflows from the commit:
   ```bash
   git rm --cached -r .github/workflows/
   git commit --amend
   ```

2. Or regenerate your GitHub token with `workflow` scope enabled.
