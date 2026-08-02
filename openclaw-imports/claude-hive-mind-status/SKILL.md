---
name: claude-hive-mind-status
description: Check Hive Mind swarm status — view active agents, task progress, consensus state, memory usage, and overall swarm health.
---

# Hive Mind Status — Swarm Health Monitor

Check the current status of a Hive Mind swarm including active agents, task progress, and system health.

## When to Use
- Checking on an active hive mind swarm
- Monitoring task progress and completion
- Diagnosing stuck or failing agents
- Reviewing consensus decisions
- Planning next actions based on current state

## Status Information

### Swarm Overview
```
🐝 Hive Mind Status
━━━━━━━━━━━━━━━━━━━━━━━━━━

Objective: [Task description]
Topology: star
Status: active

Queen Agent: strategic-queen-001
  State: coordinating
  Tasks assigned: 5
  Tasks completed: 3

Workers: 4 active / 6 max
  ├─ coder-001: implementing auth module (in-progress)
  ├─ tester-001: writing unit tests (completed)
  ├─ analyst-001: analyzing requirements (in-progress)
  └─ researcher-001: investigating patterns (completed)

Consensus: 2/3 votes cast (pending 1)
Memory: 12 entries, 4.2KB used
```

### Task Progress

| Task | Worker | Status | Progress |
|------|--------|--------|----------|
| Design API structure | architect-001 | ✅ Complete | 100% |
| Implement auth | coder-001 | 🔄 In Progress | 60% |
| Write tests | tester-001 | ✅ Complete | 100% |
| Security audit | security-001 | ⏳ Pending | 0% |
| Generate docs | writer-001 | 🔄 In Progress | 30% |

### Memory State

Shared memory entries:
- `queen/objective`: Original task description
- `queen/task-assignments`: Worker-task mapping
- `coder-001/findings`: Code implementation notes
- `tester-001/results`: Test execution results
- `consensus/pending`: Outstanding decisions

### Health Metrics

| Metric | Value | Status |
|--------|-------|--------|
| Active Workers | 4/6 | ✅ |
| Task Completion | 60% | 🔄 |
| Memory Usage | 4.2KB | ✅ |
| Consensus Resolution | 67% | ⚠️ |
| Avg Task Duration | 8m | ✅ |

## How to Check Status

### Using Memory

Read hive mind state from shared memory:
```
memory_search → "hive mind status"
memory_get → read specific state files
```

### Using File System

```bash
# Check hive mind workspace
ls -la .hive-mind/memory/
ls -la .hive-mind/logs/

# Read queen's status report
cat .hive-mind/memory/queen/status.md
```

## Status Actions

Based on status, take appropriate actions:

### If Workers Are Stuck
- Check for blockers in shared memory
- Reassign task to a different worker
- Spawn additional workers if capacity allows

### If Consensus Is Pending
- Check which workers haven't voted
- Send reminder to unresponsive workers
- Use queen's tie-breaking authority if needed

### If All Tasks Complete
- Collect and aggregate results
- Generate final report
- Clean up hive mind state
- Archive memory for future reference

### If Tasks Are Failing
- Review error logs
- Provide additional context or guidance
- Adjust approach and reassign

## Tools Used
- **read**: Read hive mind state files
- **memory_search/memory_get**: Query shared memory
- **exec**: Check process status, file system
- **write**: Update status reports

## Related Skills
- `claude-hive-mind-init` — Initialize the hive mind
- `claude-hive-mind-spawn` — Deploy worker agents

## Best Practices

1. **Check status regularly** — don't let swarms run unmonitored
2. **Act on stuck workers** — reassign or provide help quickly
3. **Track completion rate** — identify if swarm is underperforming
4. **Clean up when done** — archive results, clear memory
5. **Document decisions** — consensus outcomes should be recorded
