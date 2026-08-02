---
name: claude-performance-analysis
description: Identify and resolve performance bottlenecks — analyze execution time, agent utilization, resource constraints, and operation patterns for continuous optimization.
---

# Performance Analysis — Bottleneck Detection

Identify and resolve performance bottlenecks in your development workflow and codebase.

## When to Use
- Tasks are taking longer than expected
- Code performance needs optimization
- Agent/resource utilization seems inefficient
- Before and after performance comparisons needed
- Continuous optimization of development workflow

## Bottleneck Categories

### 1. Time Bottlenecks
- Tasks taking > 5 minutes
- Sequential operations that could parallelize
- Redundant file operations
- Slow network requests

### 2. Coordination Bottlenecks
- Single agent handling complex tasks alone
- Unbalanced agent workloads
- Poor topology selection for the task
- Excessive agent communication overhead

### 3. Resource Bottlenecks
- High operation count (> 100 per task)
- Memory constraints
- I/O limitations (disk, network)
- CPU-bound operations blocking progress

### 4. Code Bottlenecks
- O(n²) or worse algorithm complexity
- N+1 database queries
- Unnecessary re-renders or recomputations
- Missing caching opportunities

## Analysis Workflow

### Step 1: Identify Symptoms

Use `exec` to gather performance data:

```bash
# Time a command
time npm test

# Check resource usage
top -b -n 1 | head -20

# Profile a script
node --prof script.js
node --prof-process isolate-*.log

# Check disk I/O
iostat -x 1 3

# Check network latency
curl -o /dev/null -s -w "time_total: %{time_total}s\n" https://api.example.com
```

### Step 2: Profile the Code

Use `read` to examine code for common patterns:

**N+1 Query Detection:**
```javascript
// BAD: N+1 queries
users.forEach(user => {
  db.query('SELECT * FROM posts WHERE user_id = ?', [user.id]);
});

// GOOD: Single query with join
db.query('SELECT * FROM users JOIN posts ON users.id = posts.user_id');
```

**Unnecessary Recomputation:**
```javascript
// BAD: Recomputes on every call
function getResult() {
  return expensiveComputation(data);
}

// GOOD: Memoized
const cached = new Map();
function getResult(key) {
  if (cached.has(key)) return cached.get(key);
  const result = expensiveComputation(data);
  cached.set(key, result);
  return result;
}
```

### Step 3: Generate Bottleneck Report

```
📊 Performance Analysis Report
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## Detected Bottlenecks

### 🔴 Critical (1)
- N+1 database queries in user listing endpoint
  → Impact: 500ms+ per request with 100 users
  → Fix: Use JOIN query or DataLoader batching
  → Expected improvement: 90%+ latency reduction

### 🟡 Medium (2)
- Sequential file operations that could parallelize
  → Impact: 3x slower than necessary
  → Fix: Use Promise.all() for independent operations
  → Expected improvement: 60% time reduction

### ⚪ Low (1)
- Missing cache for frequently accessed config
  → Impact: Minor, repeated reads
  → Fix: Add in-memory cache with TTL
  → Expected improvement: 10-20% reduction

## Summary
- Total bottlenecks found: 4
- Estimated total improvement: 40-60%
- Priority: Fix critical first, then medium
```

### Step 4: Apply Fixes

Implement optimizations using `edit`:
1. Fix critical bottlenecks first
2. Add caching where appropriate
3. Parallelize sequential operations
4. Optimize algorithms

### Step 5: Validate

```bash
# Re-run benchmarks
time npm test

# Compare before/after
# Check that optimization didn't break functionality
npm test
```

## Improvement Strategies

### Parallelization
```javascript
// Before: Sequential (slow)
const a = await taskA();
const b = await taskB();
const c = await taskC();

// After: Parallel (fast)
const [a, b, c] = await Promise.all([taskA(), taskB(), taskC()]);
```

### Caching
```javascript
// Simple cache with TTL
const cache = new Map();
function getCached(key, ttl = 60000) {
  const entry = cache.get(key);
  if (entry && Date.now() - entry.time < ttl) return entry.value;
  const value = computeExpensive(key);
  cache.set(key, { value, time: Date.now() });
  return value;
}
```

### Lazy Loading
```javascript
// Load only when needed
const heavyModule = await import('./heavy-module.js');
```

## Continuous Optimization

The system learns from each analysis to prevent future bottlenecks:
- Track common bottleneck patterns
- Suggest proactive optimizations
- Monitor performance regressions over time

## Tools Used
- **exec**: Run profiling, timing, and resource monitoring commands
- **read**: Examine source code for patterns
- **edit**: Apply optimizations
- **subagents (sessions_spawn)**: Parallel analysis of different bottleneck categories

## Best Practices

1. **Measure first** — don't optimize without data
2. **Fix critical first** — prioritize by impact
3. **Validate after** — ensure fixes don't break things
4. **Document improvements** — track what was optimized and by how much
5. **Automate monitoring** — set up alerts for performance regressions
