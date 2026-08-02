---
name: skill-library-hygiene
description: Audit and prune the Hermes skill library — detect dead project-specific skills (hard-coded paths, absent repos, unreferenced services), universalize reusable knowledge into class-level skills, and collapse overlapping skills. Use on "make skills universal or remove" requests, library sprawl, or before snapshotting a profile.
category: meta
---

# Skill Library Hygiene

Keep the library at class-level: few broad skills, each with a rich SKILL.md +
references/, not a long flat list of narrow one-session skills.

## When to Use
- User says "make skills universal or rm them" / "clean up skills".
- Library has accumulated project-specific skills for repos no longer present.
- Before exporting/snapshotting a profile.

## Procedure

### 1. Inventory
```
find ~/.hermes/skills -maxdepth 2 -name SKILL.md
```
Read each `name:` / `category:` from frontmatter.

### 2. Detect dead skills
A skill is dead if its value is tied to a context absent on this machine:
- Hard-coded absolute paths to machines that don't exist (e.g. `/home/kt/...`,
  `/Users/<other>/...`). Grep SKILL.md bodies.
- References to repos/services not present: verify the repo path exists locally
  (`ls <path>`), grep MCP config + cron jobs for the domain keyword.
- No MCP server config, no cron jobs, no local repo mentions the domain.

### 3. Confirm nothing references it
```bash
grep -rli <domain-keyword> ~/.hermes --include=*.yaml --include=*.json 2>/dev/null \
  | grep -v '/skills/'
```
If only the skill files themselves match, removal is safe.

### 4. Decide: universalize vs remove
- **Remove** if pure project procedure (deploy steps, repo paths, service
  names) with zero reusable logic.
- **Universalize** if it holds portable knowledge (auth-token audit, a
  debugging diagnostic). Extract that into ONE class-level skill; drop the
  project wrapper.
- **Collapse** overlapping skills covering the same class into a single skill
  (e.g. three near-identical auth skills -> one `auth-token-consistency-audit`).

### 5. Apply
```bash
rm -rf ~/.hermes/skills/<dead-skill>     # whole dirs; skill_manage patches single files
# then create the universal skill via skill_manage(action='create')
```

## Gotchas
- `.skills_prompt_snapshot.json` is a **cache** regenerated on next skill load.
  Don't hand-edit it; skill dirs are the source of truth. Stale entries vanish
  on reboot after pruning.
- `rm -rf` on a skill dir may trip smart-approval's recursive-delete flag; it
  auto-approves. Safe to proceed.
- Class-level beats flat: one broad skill captures a class better than N narrow
  one-session skills. When in doubt, merge.
- Do NOT capture environment-dependent failures as skills (missing binaries,
  unconfigured creds) — those are setup, not durable technique.

See `references/dead-skill-signals.md` for a worked example. See `references/github-skill-installation.md` for GitHub skill vs CLI detection patterns.
