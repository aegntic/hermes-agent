---
name: planning-with-files
description: Structured file-based planning methodology adapted from Manus AI approach. 96.7% pass rate on benchmarks.
version: 1.0.0
category: software-development
---

# Planning with Files

Work like Manus — the AI agent company Meta acquired for $2B. File-based planning methodology with 96.7% benchmark pass rate.

## Philosophy

AI agents perform better when they plan in structured markdown files before executing. This creates a persistent, reviewable plan that survives context compaction.

## The Planning Structure

Every task gets a plan directory under `.hermes/plans/`:

```
.hermes/plans/
├── YYYY-MM-DD-task-name/
│   ├── plan.md          # The master plan
│   ├── context.md       # Background/context gathered
│   ├── tasks.md         # Atomic task breakdown
│   ├── progress.md      # What's done, what's next
│   └── decisions.md     # Key decisions and rationale
```

### plan.md template

```markdown
# Plan: [Task Name]

## Goal
[One sentence what we're building/fixing]

## Context
- [What we know]
- [Constraints]

## Approach
1. [Phase 1]
2. [Phase 2]
3. [Phase 3]

## Tasks
- [ ] Task 1 — file: path/to/file
- [ ] Task 2 — file: path/to/other
- [ ] Task 3 — verify

## Risks
- [Risk 1]: [mitigation]
```

## Workflow

1. **Gather** — Read relevant files, understand the codebase
2. **Plan** — Write plan.md with goal, context, approach, tasks
3. **Execute** — Work through tasks sequentially, updating progress.md
4. **Verify** — Run type checks, tests, lint after each phase
5. **Review** — Compare result against original plan

## When to Use

- Any task touching 3+ files
- Tasks with unclear scope at the start
- Multi-phase refactors
- When context compaction is a risk (long sessions)

## When NOT to Use

- Single-file quick fixes
- Tasks you can complete in under 5 tool calls
- Well-defined one-shot operations

## Key Rules

- Write the plan BEFORE reading code for implementation
- Each task should be completable in one context window
- Update progress.md after completing each task
- Never exceed 5 files per task phase

## Install (for reference)

```bash
npx skills add OthmanAdi/planning-with-files --skill planning-with-files -g
```

## Links

- Repo: https://github.com/OthmanAdi/planning-with-files
- Local: /home/ae/AE/01_Laboratory/vendor-tools/planning-with-files
- Skills dir: /home/ae/.hermes/skills/software-development/planning-with-files/SKILL.md https://github.com/OthmanAdi/planning-with-files
- Eval benchmarks: https://github.com/OthmanAdi/planning-with-files/blob/main/docs/evals.md
