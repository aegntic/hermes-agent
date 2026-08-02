---
name: claude-workflow-automation
description: GitHub Actions workflow automation with subagent integration — generate, optimize, and manage CI/CD pipelines that adapt to your codebase using gh CLI.
---

# Workflow Automation — GitHub Actions Integration

Integrate AI subagents with GitHub Actions to create intelligent, self-organizing CI/CD pipelines that adapt to your codebase.

## When to Use
- Setting up or optimizing GitHub Actions workflows
- Dynamic workflow generation based on codebase analysis
- Smart test selection and parallelization
- Self-healing CI/CD pipelines
- Performance regression detection

## Core Workflow

### 1. Dynamic Workflow Generation

Use `exec` to analyze the codebase and generate workflows:

```bash
# Detect project languages and frameworks
if [ -f "package.json" ]; then echo "node"; fi
if [ -f "Cargo.toml" ]; then echo "rust"; fi
if [ -f "pyproject.toml" ]; then echo "python"; fi

# Analyze existing workflows
ls -la .github/workflows/
```

Then use `write` to create optimized workflow files.

### 2. Swarm-Powered CI

```yaml
# .github/workflows/swarm-ci.yml
name: Intelligent CI
on: [push, pull_request]

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Analyze Changes
        run: |
          # Get changed files for smart test selection
          CHANGED=$(gh pr diff ${{ github.event.pull_request.number }} \
            --name-only 2>/dev/null || git diff --name-only HEAD~1)
          echo "CHANGED=$CHANGED" >> $GITHUB_ENV

  test:
    needs: analyze
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Smart Test Selection
        run: |
          # Run only tests affected by changes
          npm run test -- --changedFiles="$CHANGED"
```

### 3. Workflow Optimization

Use subagents to:
- Analyze workflow performance (slow steps, redundant jobs)
- Suggest parallelization opportunities
- Reduce redundancy and cost
- Optimize caching strategies

```bash
# Analyze workflow performance
gh run view --json jobs,conclusion --jq '.jobs[] | "\(.name): \(.conclusion)"'

# Get run times
gh run list --limit 10 --json databaseId,conclusion,createdAt,updatedAt
```

## Workflow Templates

### Multi-Language Detection
```yaml
name: Polyglot Project Handler
on: push
jobs:
  detect:
    runs-on: ubuntu-latest
    outputs:
      languages: ${{ steps.detect.outputs.languages }}
    steps:
      - uses: actions/checkout@v3
      - id: detect
        run: |
          LANGS=""
          [ -f package.json ] && LANGS="$LANGS node"
          [ -f Cargo.toml ] && LANGS="$LANGS rust"
          echo "languages=$LANGS" >> $GITHUB_OUTPUT
```

### Self-Healing Pipeline
```yaml
name: Self-Healing Pipeline
on: workflow_run
jobs:
  heal:
    if: ${{ github.event.workflow_run.conclusion == 'failure' }}
    runs-on: ubuntu-latest
    steps:
      - name: Diagnose and Fix
        run: |
          # Analyze failure, attempt auto-fix
          gh run view ${{ github.event.workflow_run.id }} --json jobs,conclusion
```

### Performance Guard
```yaml
name: Performance Guard
on: pull_request
jobs:
  perf-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Performance Regression Detection
        run: |
          # Compare performance against baseline
          npm run test:perf -- --threshold 10%
```

### Adaptive Security Scanning
```yaml
name: Intelligent Security Scan
on:
  schedule:
    - cron: '0 0 * * *'
  workflow_dispatch:
jobs:
  security:
    runs-on: ubuntu-latest
    steps:
      - name: Security Analysis
        run: |
          npm audit --json > audit-results.json
          # Create issues for critical findings
          jq -r '.vulnerabilities | to_entries[] | select(.value.severity == "high") | .key' audit-results.json | \
            while read vuln; do
              gh issue create --title "Security: $vuln" --label "security,critical"
            done
```

## Optimization Strategies

### Caching
```yaml
- uses: actions/cache@v3
  with:
    path: ~/.npm
    key: ${{ runner.os }}-node-${{ hashFiles('**/package-lock.json') }}
    restore-keys: |
      ${{ runner.os }}-node-
```

### Parallelization
- Identify independent jobs via dependency analysis
- Use matrix strategy for multi-environment testing
- Split test suites for parallel execution

### Cost Optimization
```bash
# Analyze Actions usage
gh api /repos/:owner/:repo/actions/runs --jq '.workflow_runs[] | "\(.name): \(.conclusion)"'
```

## Failure Analysis

When workflows fail, use subagents to:
1. Retrieve failure logs
2. Analyze error patterns
3. Suggest fixes
4. Create PRs for common fixes
5. Track persistent failures as issues

## Tools Used
- **exec**: `gh` CLI for workflow operations, run management
- **write**: Create/modify workflow YAML files
- **read**: Analyze existing workflows and configs
- **subagents (sessions_spawn)**: Parallel analysis, failure diagnosis, optimization
- **web_search**: Look up latest Actions best practices

## Best Practices

1. **Cache aggressively** — node_modules, build artifacts, dependencies
2. **Fail fast** — run linters and type-checks before expensive tests
3. **Use matrices** — test across multiple Node/Rust/Python versions
4. **Monitor costs** — track Actions minutes, optimize runner usage
5. **Self-heal** — auto-retry flaky tests, auto-fix common failures
