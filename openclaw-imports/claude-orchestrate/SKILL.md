---
name: claude-orchestrate
description: Coordinate complex task execution — break down and orchestrate multi-step tasks with parallel, sequential, or adaptive strategies using subagents.
---

# Orchestrate — Task Execution Coordinator

Break down and coordinate complex tasks for systematic execution. This skill coordinates subagent actions — it provides structure and planning, not direct implementation.

## When to Use
- Complex multi-step tasks requiring coordination
- Tasks with parallelizable components
- Projects that need structured execution plans
- Multi-agent coordination for large-scale work
- Any task where "just do it" isn't enough

## Orchestration Strategies

### Parallel
Execute independent components simultaneously:
```
Task: "Implement user system"
├─ [parallel] Auth backend (subagent A)
├─ [parallel] User UI (subagent B)
└─ [parallel] Database schema (subagent C)
→ [sequential] Integration testing
```

**Best for:** Tasks with independent subtasks, time-sensitive work

### Sequential
Step-by-step execution for dependent tasks:
```
Task: "Release v2.0"
├─ [step 1] Update version numbers
├─ [step 2] Run test suite
├─ [step 3] Generate changelog
├─ [step 4] Create release PR
└─ [step 5] Deploy to staging
```

**Best for:** Tasks with dependencies, deployment pipelines

### Adaptive
Dynamically adjusts based on task complexity:
```
Task: "Fix performance issues"
├─ [analyze] Identify bottlenecks
├─ [adapt] → Simple fix? → Sequential (quick path)
├─ [adapt] → Complex refactor? → Parallel (deep path)
└─ [validate] Confirm improvements
```

**Best for:** Uncertain scope, research tasks, evolving requirements

## Core Workflow

### Step 1: Task Analysis

Break down the high-level task:
1. Identify all subtasks
2. Determine dependencies between subtasks
3. Estimate complexity and time per subtask
4. Identify parallelizable work

### Step 2: Plan Creation

Create an execution plan:
```
📋 Execution Plan: [Task Name]
Strategy: [parallel/sequential/adaptive]
Priority: [critical/high/medium/low]

Phase 1: [Description]
  ├─ Task 1.1: [Detail] → [subagent type]
  ├─ Task 1.2: [Detail] → [subagent type]
  └─ Task 1.3: [Detail] → [subagent type]

Phase 2: [Description]
  ├─ Task 2.1: [Detail] → [depends on Phase 1]
  └─ Task 2.2: [Detail] → [depends on Phase 1]
```

### Step 3: Execute Plan

Spawn subagents for each phase:
- **Parallel phases**: Spawn all subagents simultaneously
- **Sequential phases**: Spawn one at a time, wait for completion
- **Adaptive phases**: Start with analysis, then decide strategy

### Step 4: Monitor & Adjust

Track progress:
- Check subagent completion
- Handle failures and retries
- Adjust plan if scope changes
- Report progress to user

### Step 5: Aggregate Results

Combine subagent outputs:
- Merge code changes
- Combine research findings
- Validate all components work together
- Generate final summary

## Example Orchestration

### "Implement Authentication System"
```
Strategy: parallel → sequential
Priority: high

Phase 1 (Parallel):
  ├─ [architect] Design auth flow and API endpoints
  ├─ [researcher] Research best practices and security requirements
  └─ [analyst] Analyze existing user model

Phase 2 (Sequential, after Phase 1):
  ├─ [coder] Implement auth backend (depends on architect)
  ├─ [coder] Implement login UI (depends on architect)
  └─ [coder] Database migrations (depends on analyst)

Phase 3 (Parallel):
  ├─ [tester] Write unit tests
  ├─ [tester] Write integration tests
  └─ [security] Security audit

Phase 4 (Sequential):
  └─ [coordinator] Final integration testing and documentation
```

## Priority Levels

| Level | Description | Behavior |
|-------|-------------|----------|
| **Critical** | Blocking issue | Immediate execution, all resources |
| **High** | Important feature | Priority scheduling, fail-fast |
| **Medium** | Enhancement | Normal scheduling, retry on failure |
| **Low** | Nice to have | Background execution, best-effort |

## Tools Used
- **subagents (sessions_spawn)**: Spawn workers for each task
- **read/write/edit**: Create and manage execution plans
- **exec**: Run implementation tasks
- **memory_search/memory_get**: Track orchestration state

## Important Notes

- ✅ This skill provides coordination and structure
- ✅ Subagents perform actual implementation
- ❌ The orchestrator does NOT write code directly
- ❌ The orchestrator does NOT execute commands directly
- ❌ The orchestrator does NOT access files for implementation

## Best Practices

1. **Start with analysis** — understand the full scope before planning
2. **Maximize parallelism** — identify independent work
3. **Set clear priorities** — not everything is critical
4. **Monitor progress** — check on subagents regularly
5. **Handle failures gracefully** — have retry and fallback plans
6. **Keep the user informed** — regular progress updates
