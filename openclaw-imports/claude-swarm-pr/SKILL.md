---
name: claude-swarm-pr
description: Manage AI subagent swarms through GitHub Pull Requests — PR-based swarm creation, label-driven agent assignment, automated code review, and merge automation.
---

# Swarm PR — Managing Swarms Through Pull Requests

Create and manage AI swarms directly from GitHub Pull Requests, enabling seamless integration with your development workflow.

## When to Use
- Automating PR review with specialized agents
- Creating swarms based on PR labels and content
- Coordinating multi-PR work across a project
- Auto-fixing PR issues
- PR-based agent deployment and management

## Core Workflow

### 1. PR-Based Swarm Initialization

Use `exec` with `gh` CLI:

```bash
# Get PR details for swarm context
PR_NUM=123
PR_DATA=$(gh pr view $PR_NUM --json files,additions,deletions,title,body,labels)
PR_DIFF=$(gh pr diff $PR_NUM)

# Analyze PR to determine swarm configuration
# Based on labels, files changed, and diff size
```

### 2. Label-Driven Agent Assignment

Map PR labels to agent types:

| Label | Spawned Agents |
|-------|---------------|
| `bug` | debugger, tester |
| `feature` | architect, coder, tester |
| `refactor` | analyst, coder |
| `docs` | researcher, writer |
| `performance` | analyst, optimizer |
| `security` | security-reviewer, tester |

### 3. Size-Based Topology

- **Small PR** (< 100 lines): Minimal — 2 agents, parallel
- **Medium PR** (100-500 lines): Standard — 3-4 agents, mesh
- **Large PR** (> 500 lines): Comprehensive — 5+ agents, hierarchical

### 4. Automated Swarm Review

Spawn subagents for parallel review:

```bash
# Post initial swarm status
gh pr comment $PR_NUM --body "🔍 Multi-agent review initiated"

# After agents complete, post results
gh pr comment $PR_NUM --body "## 📊 Swarm Review Results

### Security Agent
- ✅ No critical issues found
- ⚠️ 1 minor: Consider input validation

### Performance Agent
- ✅ No regression detected
- 💡 Suggestion: Cache this query result

### Architecture Agent
- ✅ Follows existing patterns
- 💡 Consider extracting helper function"

# Update PR labels based on results
gh pr edit $PR_NUM --add-label "reviewed"
```

### 5. Auto-Fix PR Issues

```bash
# Swarm can auto-fix common issues
# Clone, fix, push, and update PR

# If swarm identifies lint issues:
gh pr edit $PR_NUM --add-label "auto-fix-pending"

# After fixing:
gh pr comment $PR_NUM --body "🔧 Auto-fix applied: Resolved 3 lint issues"
gh pr edit $PR_NUM --remove-label "auto-fix-pending"
```

### 6. Merge Automation

```bash
# Check if swarm approves merge
# All agents passed, reviews approved
REVIEWS=$(gh pr view $PR_NUM --json reviews --jq '.reviews | length')

if [ "$REVIEWS" -ge 1 ]; then
  # Check CI status
  gh pr checks $PR_NUM

  # Enable auto-merge
  gh pr merge $PR_NUM --auto --squash
fi
```

## PR Comment Commands

Allow swarm commands via PR comments:

```markdown
/swarm status       — Show current swarm status
/swarm review       — Trigger comprehensive review
/swarm fix          — Auto-fix detected issues
/swarm test         — Run test suite
/swarm security     — Run security scan only
```

## Multi-PR Coordination

### Related PR Management
```bash
# Find related PRs by label or topic
gh pr list --label "feature-x" --state open --json number,title

# Link related PRs
gh pr comment 123 --body "Related: #124, #125"
```

### PR Dependency Analysis
- Analyze which PRs depend on each other
- Suggest merge order
- Detect conflicts between related PRs

## Configuration

### PR Template Addition
Add to `.github/pull_request_template.md`:

```markdown
## Swarm Configuration
- Topology: [mesh/hierarchical]
- Max Agents: [number]
- Auto-spawn: [yes/no]
- Priority: [high/medium/low]

## Tasks for Swarm
- [ ] Task 1
- [ ] Task 2
```

### Status Checks
Require swarm completion before merge:
```yaml
required_status_checks:
  contexts:
    - "swarm/review-complete"
    - "swarm/tests-pass"
```

## PR Swarm Analytics

Track metrics:
- Completion time per PR size
- Agent efficiency (issues found per review)
- False positive rate
- Auto-fix success rate

## Tools Used
- **exec**: `gh` CLI for all PR operations
- **subagents (sessions_spawn)**: Parallel review agents
- **read**: Read PR diff and changed files for analysis
- **write/edit**: Auto-fix PR issues
- **message**: Notify team of swarm results

## Best Practices

1. **Auto-trigger on PR open** — don't wait for manual requests
2. **Size-aware routing** — don't over-provision small PRs
3. **Non-blocking by default** — comment, don't request changes (unless critical)
4. **Track metrics** — measure swarm effectiveness over time
5. **Learn from history** — improve suggestions based on past reviews
