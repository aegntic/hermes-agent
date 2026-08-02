---
name: claude-pair-start
description: Start a pair programming session — configure driver/navigator/switch modes with real-time verification, continuous code review, and automated testing.
---

# Pair Programming — Start Session

Start a new pair programming session with AI assistance, featuring driver/navigator modes, real-time verification, and automated testing.

## When to Use
- Starting a focused coding session with AI collaboration
- Refactoring existing code with expert guidance
- Test-driven development with continuous validation
- Debugging with systematic analysis
- Learning new patterns or frameworks

## Modes

### Driver Mode
You write code while the AI:
- Provides real-time suggestions
- Reviews changes instantly
- Catches potential issues
- Suggests improvements

**Best for:** Feature development, implementation tasks, code writing

### Navigator Mode
AI writes code while you:
- Provide high-level guidance
- Review generated code
- Request modifications
- Control direction

**Best for:** Boilerplate generation, repetitive patterns, exploratory coding

### Switch Mode
Automatically alternates roles at configurable intervals:
- Default: 10-minute intervals
- Configurable timing
- Smooth context handoffs

**Best for:** Extended sessions, balanced collaboration, learning

## Focus Areas

| Area | Description |
|------|-------------|
| **Refactor** | Code structure, patterns, performance, readability |
| **Test** | TDD, coverage improvement, edge cases, mocks |
| **Debug** | Issue identification, root cause analysis, prevention |
| **Implement** | Features, APIs, UI components, business logic |

## Session Startup

### Configuration
```
Mode: [driver/navigator/switch]
Focus: [refactor/test/debug/implement]
Language: [javascript/typescript/python/rust]
Verification: [on/off] (threshold: 0.95)
Testing: [auto-run on change]
Review: [continuous/incremental]
```

### Initialization Steps
1. **Select mode** based on task type
2. **Set focus area** (refactor, test, debug, implement)
3. **Configure quality gates** (verification threshold, test coverage)
4. **Load project context** (read relevant files, understand structure)
5. **Begin collaboration**

## Quality Features

### Real-Time Verification
- Truth scoring on changes (configurable threshold, default 0.95)
- Automatic rollback on failures
- Quality gates before commits
- Continuous monitoring

### Code Review
- Instant feedback on every change
- Best practice enforcement
- Security scanning
- Performance analysis

### Automated Testing
- Test generation for new code
- Coverage tracking
- Integration suggestions
- Regression prevention

## Session Example Output

```
👥 Pair Programming Session Started
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Session ID: pair_001
Mode: Switch (10m intervals)
Focus: Implementation
Language: TypeScript

Verification: ✅ Enabled (0.95 threshold)
Testing: ✅ Auto-run on change
Review: ✅ Continuous

Current Role: DRIVER (you)
AI Navigator: Ready...

📝 Workspace: /path/to/project
📊 Quality Score: 0.972 ✅
🧪 Test Coverage: 84%
```

## Best Practices

1. **Define clear goals** — know what you want to accomplish
2. **Choose mode wisely** — driver for writing, navigator for generation
3. **Enable verification** — especially for critical code
4. **Test continuously** — catch issues early
5. **Document decisions** — note why choices were made

## Tools Used
- **read**: Load project context and files
- **write/edit**: Make code changes
- **exec**: Run tests, linters, type-checkers
- **subagents (sessions_spawn)**: Parallel analysis tasks
- **memory_search/memory_get**: Recall session context

## Related Skills
- `claude-pair-config` — Configure pair programming defaults and profiles
