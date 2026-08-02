---
name: claude-hive-mind-init
description: Initialize the Hive Mind collective intelligence system — set up shared memory, queen agent coordination, and worker agent topology for complex multi-agent problem solving.
---

# Hive Mind Init — Initialize Collective Intelligence

Initialize the Hive Mind collective intelligence system for coordinated multi-agent problem solving.

## When to Use
- Starting a complex task requiring multiple specialized agents
- Setting up a persistent agent coordination system
- Multi-phase projects that need shared state across sessions
- Research and development requiring diverse expertise

## What Hive Mind Provides

- **Queen Agent**: Strategic coordination and task delegation
- **Worker Agents**: Specialized subagents for parallel execution
- **Shared Memory**: Persistent state across agents
- **Consensus Engine**: Conflict resolution and decision making
- **Topology Management**: Optimal agent communication patterns

## Initialization Workflow

### Step 1: Assess Requirements

Determine:
- Objective: What problem needs solving?
- Complexity: How many agents are needed?
- Duration: Single session or persistent?
- Expertise needed: What specializations?

### Step 2: Choose Topology

| Topology | Best For | Agents |
|----------|----------|--------|
| **Star** | Central coordination | Queen + workers |
| **Mesh** | Peer collaboration | All agents equal |
| **Hierarchical** | Complex projects | Multi-level management |
| **Ring** | Sequential processing | Ordered handoffs |

### Step 3: Initialize System

Set up the hive mind infrastructure:

```bash
# Create hive mind workspace
mkdir -p .hive-mind/{memory,logs,config}

# Initialize shared memory
# Store in workspace or persistent location
```

Use `write` to create configuration:

```yaml
# .hive-mind/config.yaml
hive_mind:
  objective: "[Task description]"
  topology: "star"
  queen:
    type: "strategic"  # strategic, tactical, adaptive
    model: "default"
  workers:
    max: 6
    types: [coder, analyst, tester, researcher, writer]
  memory:
    type: "shared"
    persistence: true
  consensus:
    algorithm: "majority"  # majority, weighted, unanimous
```

### Step 4: Initialize Shared Memory

Create memory store for agent coordination:
- Task queue and assignments
- Progress tracking
- Decision log
- Knowledge base

### Step 5: Spawn Queen Agent

The queen agent coordinates all activity:
- Breaks down the objective into tasks
- Assigns tasks to workers based on expertise
- Monitors progress and adjusts strategy
- Resolves conflicts between workers

## Queen Agent Types

| Type | Behavior |
|------|----------|
| **Strategic** | Long-term planning, milestone-based |
| **Tactical** | Task-focused, immediate execution |
| **Adaptive** | Dynamically adjusts based on results |

## Consensus Algorithms

| Algorithm | Use Case |
|-----------|----------|
| **Majority** | Quick decisions, 50%+1 threshold |
| **Weighted** | Expertise-weighted voting |
| **Unanimous** | Critical decisions, all must agree |

## Force Reinitialize

To reset the hive mind and start fresh:
```bash
# Clear existing state
rm -rf .hive-mind/memory/*
rm -rf .hive-mind/logs/*

# Reinitialize with new config
```

## Tools Used
- **write**: Create hive mind configuration and memory files
- **read**: Load existing hive mind state
- **exec**: Set up workspace directories
- **subagents (sessions_spawn)**: Spawn queen and worker agents
- **memory_search/memory_get**: Persistent shared memory across sessions

## Related Skills
- `claude-hive-mind-spawn` — Spawn worker agents with objectives
- `claude-hive-mind-status` — Check hive mind status and progress

## Best Practices

1. **Start with star topology** — simplest to manage
2. **Define clear objective** — queen needs direction
3. **Use shared memory** — enables cross-session persistence
4. **Monitor progress** — use status checks regularly
5. **Clean up when done** — don't leave stale hive mind state
