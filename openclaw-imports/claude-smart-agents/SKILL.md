---
name: claude-smart-agents
description: Automatic subagent spawning based on context — file type detection, task complexity analysis, and dynamic scaling for optimal agent selection.
---

# Smart Agents — Auto-Spawning System

Automatically spawn the right subagents at the right time based on file types, task complexity, and workload analysis.

## When to Use
- When working on multi-faceted tasks that benefit from specialization
- When task complexity suggests multiple agents would be faster
- When different file types need different expertise
- When workload justifies parallel agent deployment

## Auto-Spawning Triggers

### File Type Detection
When editing files, auto-spawn appropriate agents:

| File Types | Spawned Agent |
|-----------|---------------|
| `.ts`, `.tsx`, `.js`, `.jsx` | Coder (TypeScript/JavaScript) |
| `.rs` | Coder (Rust) |
| `.py` | Coder (Python) |
| `.md`, `.mdx` | Researcher / Writer |
| `.json`, `.yaml`, `.toml` | Analyst (Config) |
| `.css`, `.scss`, `.html` | Designer / Coder (Frontend) |
| Multiple types simultaneously | Coordinator + specialized agents |

### Task Complexity Analysis

```
Simple task: "Fix typo in README"
→ Single agent, direct execution

Medium task: "Add error handling to API endpoints"
→ Coder + Tester (sequential)

Complex task: "Implement OAuth with Google provider"
→ Architect + Coder + Tester + Security (parallel then sequential)

Very Complex: "Migrate from REST to GraphQL"
→ Architect + Coder + Coder + Tester + Writer + Migration specialist
```

### Dynamic Scaling
Monitor workload and spawn additional agents when:
- Task queue grows beyond single-agent capacity
- Task complexity increases mid-execution
- Parallel opportunities are identified
- A specialized agent is needed for a specific subtask

## Configuration

```yaml
# Smart agent configuration
smart_agents:
  enabled: true
  strategy: "auto"  # auto, conservative, aggressive
  
  file_type_mapping:
    typescript: ["coder", "tester"]
    rust: ["coder", "tester"]
    python: ["coder", "tester"]
    markdown: ["researcher", "writer"]
    config: ["analyst"]
    
  complexity_thresholds:
    simple: 1       # Single agent
    medium: 3       # 2-3 agents
    complex: 5      # 4-6 agents
    very_complex: 8 # 6-8 agents
    
  scaling:
    max_agents: 8
    spawn_on_queue_growth: true
    despawn_on_completion: true
```

## Agent Types

| Agent | Expertise | Spawned When |
|-------|-----------|-------------|
| **Coder** | Implementation, refactoring | Source code files |
| **Tester** | Test writing, validation | After code changes |
| **Analyst** | Data analysis, patterns | Config/data files |
| **Researcher** | Investigation, solutions | New problems, unknowns |
| **Writer** | Documentation, guides | Markdown, docs needed |
| **Architect** | System design | Complex/new systems |
| **Security** | Vulnerability scanning | Auth, crypto, user input |
| **Optimizer** | Performance tuning | Slow code, bottlenecks |

## Usage Patterns

### Pattern 1: File-Driven
Working on a TypeScript file → auto-spawn Coder
Working on test file → auto-spawn Tester
Working on docs → auto-spawn Writer

### Pattern 2: Task-Driven
User asks to "implement feature X" → analyze complexity → spawn appropriate swarm

### Pattern 3: Context-Driven
Detect project type from workspace → pre-configure agent types
Detect framework from dependencies → use framework-specific agents

## Monitoring

Track agent deployment:
- Active agents and their current tasks
- Agent utilization rates
- Spawn/despawn frequency
- Task completion efficiency

## Benefits

- 🤖 **Zero manual management** — agents spawn based on context
- 🎯 **Perfect selection** — right agent for the right task
- 📈 **Dynamic scaling** — grow and shrink with workload
- 💾 **Resource efficient** — despawn when no longer needed

## Tools Used
- **subagents (sessions_spawn)**: Spawn and manage agents
- **read**: Detect file types and project context
- **exec**: Analyze project structure and dependencies
- **memory_search/memory_get**: Track agent deployment history

## Best Practices

1. **Let the system auto-detect** — don't manually specify agents unless needed
2. **Set reasonable limits** — max 8 agents to avoid overhead
3. **Monitor utilization** — if agents sit idle, reduce max
4. **Trust the complexity analysis** — the system knows when to scale
5. **Clean up** — agents should auto-despawn when tasks complete
