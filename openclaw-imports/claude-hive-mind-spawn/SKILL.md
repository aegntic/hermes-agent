---
name: claude-hive-mind-spawn
description: Spawn a Hive Mind swarm with queen-led coordination — deploy specialized worker subagents for parallel task execution with consensus and shared memory.
---

# Hive Mind Spawn — Deploy Worker Swarm

Spawn a Hive Mind swarm with queen-led coordination for parallel task execution.

## When to Use
- After initializing a hive mind (`claude-hive-mind-init`)
- Deploying workers for a specific objective
- Parallel execution of specialized tasks
- Coordinated research and development
- Multi-expertise problem solving

## Core Workflow

### Step 1: Define Objective

Clearly state what the swarm needs to accomplish:
```
"Build a REST API with authentication and CRUD operations"
"Research and compare 5 ML frameworks for NLP tasks"
"Refactor the codebase to use dependency injection"
```

### Step 2: Configure Swarm

Choose swarm parameters:

```yaml
# Spawn configuration
queen_type: "strategic"     # strategic, tactical, adaptive
max_workers: 6              # Number of parallel agents
consensus: "majority"       # majority, weighted, unanimous
objective: "[Task description]"
```

### Step 3: Spawn Workers

Use `sessions_spawn` (subagents) to deploy specialized workers:

| Worker Type | Role | Best For |
|-------------|------|----------|
| **Coder** | Implementation | Writing code, fixing bugs |
| **Analyst** | Analysis | Data analysis, requirements |
| **Tester** | Validation | Writing tests, QA |
| **Researcher** | Investigation | Finding solutions, docs |
| **Writer** | Documentation | Docs, guides, reports |
| **Architect** | Design | System design, patterns |
| **Optimizer** | Performance | Speed, memory, efficiency |
| **Security** | Hardening | Vulnerability scanning, fixes |

### Step 4: Task Distribution

The queen agent distributes work:
1. Analyze objective and break into subtasks
2. Match subtasks to worker expertise
3. Assign tasks considering worker capacity
4. Monitor progress and rebalance if needed

### Step 5: Consensus & Coordination

Workers communicate through shared memory:
- Report task completion
- Share findings and discoveries
- Request help on blockers
- Vote on design decisions

### Step 6: Collect Results

Queen agent aggregates worker output:
- Merge code changes
- Combine research findings
- Validate test results
- Generate final report

## Usage Examples

### API Development
```
Objective: "Build REST API with auth and CRUD"
Queen: strategic
Workers:
  - Architect: Design API structure and endpoints
  - Coder: Implement endpoints and auth
  - Tester: Write unit and integration tests
  - Security: Audit authentication flow
  - Writer: Generate API documentation
```

### Research Task
```
Objective: "Compare ML frameworks for NLP"
Queen: adaptive
Workers:
  - Researcher: Gather framework information
  - Analyst: Compare features and benchmarks
  - Writer: Compile comparison report
```

### Refactoring
```
Objective: "Refactor to dependency injection"
Queen: tactical
Workers:
  - Analyst: Identify coupling points
  - Architect: Design DI structure
  - Coder: Implement refactoring
  - Tester: Ensure tests still pass
```

## Monitoring

Track swarm progress:
- Active workers and their current tasks
- Task completion rate
- Consensus votes
- Shared memory size

## Tools Used
- **subagents (sessions_spawn)**: Spawn queen and worker agents
- **write**: Create task assignments and shared memory
- **read**: Load swarm state and progress
- **memory_search/memory_get**: Shared memory for coordination
- **exec**: Run code, tests, and analysis tasks

## Related Skills
- `claude-hive-mind-init` — Initialize the hive mind system
- `claude-hive-mind-status` — Check swarm progress

## Best Practices

1. **Match workers to tasks** — don't assign coding to researchers
2. **Keep queen informed** — workers should report progress
3. **Use consensus wisely** — not every decision needs a vote
4. **Limit swarm size** — 4-6 workers is optimal for most tasks
5. **Collect results systematically** — queen should aggregate, not discard
