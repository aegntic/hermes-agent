---
name: claude-project-board-sync
description: Synchronize subagent swarms with GitHub Projects for visual task management, progress tracking, and team coordination using gh CLI.
---

# Project Board Sync — GitHub Projects Integration

Synchronize AI swarms with GitHub Projects for visual task management, progress tracking, and team coordination.

## When to Use
- Setting up GitHub Projects boards for development workflows
- Syncing swarm task status to project cards
- Sprint planning and milestone tracking
- Team workload visualization
- Automated card management

## Core Workflow

### 1. Board Initialization

Use `exec` with `gh` CLI:

```bash
# List projects
gh project list --owner @me

# Create a new project
gh project create --owner @me --title "Development Board"

# Get project details
PROJECT_ID=$(gh project list --owner @me --format json | \
  jq -r '.projects[] | select(.title == "Development Board") | .id')
```

### 2. Task Synchronization

Map swarm task status to board columns:
- `pending` → Backlog
- `assigned` → Ready
- `in_progress` → In Progress
- `review` → Review
- `completed` → Done
- `blocked` → Blocked

### 3. Add Issues to Project

```bash
# Add issue to project
gh project item-add $PROJECT_ID --owner @me \
  --url "https://github.com/owner/repo/issues/123"

# Bulk add issues with a specific label
gh issue list --label "enhancement" --json number --jq '.[].number' | while read issue; do
  gh project item-add $PROJECT_ID --owner @me \
    --url "https://github.com/$GITHUB_REPOSITORY/issues/$issue"
done
```

### 4. Create Custom Fields

```bash
# Add custom field for swarm tracking
gh project field-create $PROJECT_ID --owner @me \
  --name "Priority" \
  --data-type "SINGLE_SELECT" \
  --single-select-options "Critical,High,Medium,Low"
```

## Configuration

Create `.github/board-sync.yml`:

```yaml
version: 1
project:
  name: "AI Development Board"

mapping:
  status:
    pending: "Backlog"
    in_progress: "In Progress"
    review: "Review"
    completed: "Done"
    blocked: "Blocked"

  agents:
    coder: "🔧 Development"
    tester: "🧪 Testing"
    analyst: "📊 Analysis"

  priority:
    critical: "🔴 Critical"
    high: "🟡 High"
    medium: "🟢 Medium"
    low: "⚪ Low"
```

## Board Views

### Swarm Overview
Group by status, filter open items, sort by priority descending.

### Agent Workload
Group by assignee, show task count, ETA, and completion status.

### Sprint Progress
Date-based roadmap view grouped by milestone.

## Automation Features

### Auto-Assignment
Use subagents to balance workload:
1. Analyze current card distribution
2. Match task type to agent expertise
3. Assign considering existing workload
4. Notify assignees

### Progress Tracking
Track burndown, velocity, and cycle time:
```bash
# Get project data for analytics
gh project item-list $PROJECT_ID --owner @me --format json --limit 100
```

### Smart Card Movement
Automatically move cards based on conditions:
- All subtasks done → Move to Review
- Tests pass → Move to Done
- PR merged → Close card

## Sprint Management

### Sprint Setup
1. Create milestone for sprint
2. Populate board from backlog
3. Assign capacity-based workload
4. Set sprint boundaries

### Standup Reports
Generate daily standup from board state:
```bash
# Collect team progress from project items
gh project item-list $PROJECT_ID --owner @me --format json | \
  jq -r '.items[] | "\(.content.title): \(.status)"'
```

## Best Practices

1. **Consistent column structure** — define clear workflow stages
2. **Regular board grooming** — archive completed, re-prioritize stale
3. **Label strategy** — maintain consistent labeling across board and issues
4. **WIP limits** — cap In Progress to prevent overload
5. **Automation rules** — minimize manual card movement

## Tools Used
- **exec**: `gh project` CLI for all GitHub Projects operations
- **exec**: `gh issue` for issue-to-card mapping
- **subagents (sessions_spawn)**: Auto-assignment, progress tracking, analytics
- **read/write**: Board configuration and reporting
- **message**: Team notifications for standups and deadlines

## Troubleshooting

### Sync Issues
```bash
# Check project permissions
gh project list --owner @me

# Verify item additions
gh project item-list $PROJECT_ID --owner @me --format json
```

### Performance
- Archive completed items regularly
- Limit view complexity
- Use filters to reduce data volume
