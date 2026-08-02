---
name: claude-swarm-issue
description: AI swarm-driven issue management — create, track, and coordinate GitHub issues using subagents for automated progress updates and multi-issue project coordination.
---

# Swarm Issue — AI-Driven Issue Management

Intelligent issue management and project coordination with subagent integration for automated tracking, progress monitoring, and team coordination.

## When to Use
- Creating comprehensive issues with smart templates
- Coordinating multi-issue projects
- Automated progress tracking on complex issues
- Cross-repository issue synchronization
- Sprint and milestone management

## Core Workflow

### 1. Create Issues with Smart Templates

Use `exec` with `gh` CLI:

```bash
# Create issue with labels and assignees
gh issue create \
  --title "Feature: Advanced GitHub Integration" \
  --body "$(cat issue-template.md)" \
  --label "feature,github,high-priority" \
  --assignee username

# Batch create related issues
gh issue create --title "Bug: PR merge conflicts" --label "bug,urgent"
gh issue create --title "Docs: Update integration guides" --label "documentation"
```

### 2. Automated Progress Updates

Spawn subagents to monitor and update issue progress:
- Read issue details and linked PRs
- Check commit history for relevant changes
- Update issue comments with progress
- Move issues through workflow states

```bash
# Post progress comment
gh issue comment 54 --body "## 🚀 Progress Update

### Completed
- ✅ Architecture review completed
- ✅ Dependency analysis finished

### Current Status
- 🔄 Documentation review in progress
- 📊 Integration score: 89%"

# Update labels based on progress
gh issue edit 54 --add-label "in-progress"
```

### 3. Multi-Issue Coordination

For project-level management:
```bash
# Search and coordinate related issues
gh issue list --label "integration" --json number,title,state

# Update milestone across issues
gh issue edit 54 --milestone "v2.0"

# Cross-reference related issues
gh issue comment 54 --body "Related: #55, #56"
```

## Issue Templates

### Feature Request Template
```markdown
## 🚀 Feature Request

### Description
[Clear description of the feature]

### Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Tests pass

### Technical Approach
[Implementation details]

### Priority
[high/medium/low]
```

### Bug Report Template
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
- Package: [name and version]
- Node.js: [version]

### Investigation Plan
- [ ] Root cause analysis
- [ ] Fix implementation
- [ ] Regression testing
```

### Integration Task Template
```markdown
## 🔄 Integration Task

### Overview
[Brief description]

### Objectives
- [ ] Component A integration
- [ ] Component B validation
- [ ] Testing and verification

### Integration Areas
#### Dependencies
- [ ] Package updates
- [ ] Version compatibility

#### Testing
- [ ] Unit tests
- [ ] Integration tests
- [ ] E2E validation
```

## Batch Operations

### Project Initialization
Create a set of related issues for a new project/initiative:

```bash
# Create tracking issue
TRACKING=$(gh issue create --title "Project: X Initiative" --label "project" --json number -q .number)

# Create sub-issues referencing parent
gh issue create --title "Task 1: Setup" --body "Part of #$TRACKING" --label "task"
gh issue create --title "Task 2: Implement" --body "Part of #$TRACKING" --label "task"
gh issue create --title "Task 3: Test" --body "Part of #$TRACKING" --label "task"
```

### Issue Lifecycle Management
1. **Create** issues from requirements or bugs
2. **Triage** — label, prioritize, assign milestones
3. **Track** — automated progress updates via subagents
4. **Link** to PRs for traceability
5. **Close** when PRs are merged

## Smart Labeling Strategy

| Label | Purpose |
|-------|---------|
| `bug`, `feature`, `docs`, `refactor` | Type classification |
| `critical`, `high`, `medium`, `low` | Priority |
| `in-progress`, `needs-review`, `blocked` | Status |
| `security`, `performance`, `accessibility` | Domain |
| `good-first-issue` | Community contribution |

## Tools Used
- **exec**: `gh` CLI for all GitHub issue operations
- **subagents (sessions_spawn)**: Parallel issue analysis and progress tracking
- **read/write**: Issue template management
- **web_search**: Research solutions for complex issues
- **memory_search/memory_get**: Track issue context across sessions

## Best Practices

1. **Always link issues to PRs** — maintain traceability
2. **Use consistent templates** — standardize issue quality
3. **Automate progress updates** — reduce manual overhead
4. **Batch related operations** — create/update multiple issues efficiently
5. **Track milestones** — keep project timelines visible
