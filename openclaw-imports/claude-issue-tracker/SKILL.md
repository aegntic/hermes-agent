---
name: claude-issue-tracker
description: Intelligent GitHub issue management — automated issue creation with smart templates, progress tracking via subagents, milestone coordination, and cross-repo synchronization.
---

# Issue Tracker — Intelligent Issue Management

Intelligent issue management and project coordination with automated tracking, progress monitoring, and team coordination.

## When to Use
- Creating well-structured issues with smart templates
- Tracking issue progress automatically
- Managing sprints and milestones
- Coordinating multi-issue projects
- Cross-repository issue management

## Core Workflow

### 1. Create Issues

Use `exec` with `gh` CLI:

```bash
# Create issue with template
gh issue create \
  --title "Feature: User authentication system" \
  --label "feature,high-priority" \
  --assignee username \
  --milestone "v2.0" \
  --body "$(cat issue-template.md)"

# Batch create related issues
for title in "Setup auth backend" "Create login UI" "Write auth tests"; do
  gh issue create --title "Auth: $title" --label "auth,task" --body "Part of auth initiative"
done

# Create from file
gh issue create --title "Bug: Memory leak" --body-file bug-report.md
```

### 2. Smart Labeling

```bash
# Auto-label based on content
# Features → feature, enhancement
# Bugs → bug, regression
# Docs → documentation
# Performance → performance, optimization

# Apply labels
gh issue edit 42 --add-label "in-progress,high-priority"

# Remove completed labels
gh issue edit 42 --remove-label "needs-triage"
```

### 3. Progress Tracking

Spawn subagents to monitor issue progress:
- Check linked PRs for merge status
- Analyze commit messages for relevant changes
- Update issue comments with progress reports
- Move issues through workflow states

```bash
# Link PR to issue
gh pr create --title "Fix auth" --body "Closes #42"

# Post progress update
gh issue comment 42 --body "## Progress
- ✅ Backend auth implemented
- 🔄 UI in progress
- ⏳ Tests pending"

# Update milestone progress
gh issue edit 42 --milestone "v2.0"
```

### 4. Search and Filter

```bash
# Find open issues by label
gh issue list --label "bug" --state open --json number,title,labels

# Search by content
gh search issues "memory leak" --repo aegntic/repo

# Get issue statistics
gh issue list --state all --json number --jq 'length'
```

## Issue Templates

### Bug Report
```markdown
## 🐛 Bug Report
### Problem
[Clear description]

### Steps to Reproduce
1. Step 1
2. Step 2

### Expected vs Actual
- Expected: [what should happen]
- Actual: [what happens]

### Environment
- Version: [x.y.z]
- OS: [platform]
```

### Feature Request
```markdown
## 🚀 Feature Request
### Description
[What and why]

### Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2

### Technical Approach
[Implementation plan]
```

### Task/Chore
```markdown
## ✅ Task
### Objective
[What needs to be done]

### Steps
1. Step 1
2. Step 2

### Definition of Done
- [ ] Complete
- [ ] Tested
- [ ] Documented
```

## Project Coordination

### Milestone Management
```bash
# Create milestone
gh api repos/:owner/:repo/milestones \
  --method POST \
  -f title="v2.0" \
  -f description="Next major release" \
  -f due_on="2024-03-01T00:00:00Z"

# List milestone progress
gh issue list --milestone "v2.0" --state all --json number,state
```

### Sprint Tracking
- Group issues by sprint
- Track velocity (issues closed per sprint)
- Monitor burndown
- Identify blockers

## Cross-Repo Issue Management

```bash
# Create tracking issue in main repo
MAIN_ISSUE=$(gh issue create --title "Cross-Repo: Update X" --json number -q .number)

# Create sub-issues in related repos
gh issue create --repo aegntic/repo-a --title "Update X in repo-a" --body "Tracks #$MAIN_ISSUE"
gh issue create --repo aegntic/repo-b --title "Update X in repo-b" --body "Tracks #$MAIN_ISSUE"
```

## Workflow Automation

### Auto-Triage
- New issues get labeled based on title/keywords
- Assign to appropriate team member based on area
- Set priority based on labels

### Progress Reports
Generate periodic status reports:
```bash
# Weekly status
gh issue list --state open --json number,title,labels,assignees,milestone \
  --jq 'group_by(.labels[0].name) | map({label: .[0].labels[0].name, count: length, issues: map(.title)})'
```

## Tools Used
- **exec**: `gh` CLI for all GitHub issue operations
- **subagents (sessions_spawn)**: Parallel issue analysis, progress tracking
- **read/write**: Issue template management, report generation
- **memory_search/memory_get**: Track issue patterns and context

## Best Practices

1. **Always use templates** — standardize issue quality
2. **Link PRs to issues** — maintain traceability ("Closes #42")
3. **Label consistently** — maintain a defined label taxonomy
4. **Track milestones** — keep project timelines visible
5. **Close issues promptly** — don't let stale issues accumulate
6. **Automate progress updates** — reduce manual overhead
