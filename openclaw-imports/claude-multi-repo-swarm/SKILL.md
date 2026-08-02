---
name: claude-multi-repo-swarm
description: Cross-repository swarm orchestration — coordinate AI subagents across multiple GitHub repos for organization-wide automation, dependency management, and synchronized operations.
---

# Multi-Repo Swarm — Cross-Repository Orchestration

Coordinate AI swarms across multiple repositories, enabling organization-wide automation and intelligent cross-project collaboration.

## When to Use
- Applying changes across multiple repositories
- Coordinating microservices development
- Updating shared dependencies organization-wide
- Cross-team collaboration workflows
- Monorepo migration planning

## Core Workflow

### 1. Repository Discovery

Use `exec` with `gh` CLI to discover related repos:

```bash
# List org repositories matching criteria
gh repo list my-org --limit 100 --json name,description,languages

# Find repos with specific dependencies
gh repo list my-org --json name | jq -r '.[].name' | while read repo; do
  gh api repos/my-org/$repo/contents/package.json 2>/dev/null | \
    jq -r '.content' | base64 -d | grep -q '"typescript"' && echo "$repo"
done
```

### 2. Synchronized Operations

For each target repository, spawn a subagent that:
1. Clones the repo: `gh repo clone org/repo /tmp/repo -- --depth=1`
2. Executes the required task
3. Tests the changes
4. Creates a PR if changes exist

```bash
# Clone, modify, and create PR per repo
gh repo clone org/$repo /tmp/$repo -- --depth=1
cd /tmp/$repo
# ... make changes ...
git checkout -b feat/my-change
git add -A && git commit -m "feat: coordinated change"
git push origin HEAD
gh pr create --title "Coordinated change" --body "Cross-repo update" --label "automated"
```

### 3. Cross-Repo PR Tracking

Create a tracking issue and link all related PRs:
```bash
TRACKING=$(gh issue create --title "Cross-Repo: Update X" --label "tracking" --json number -q .number)
# Reference in each PR body: "Part of #$TRACKING"
```

## Configuration

Create `.swarm/multi-repo.yml`:

```yaml
version: 1
organization: my-org
repositories:
  - name: frontend
    role: ui
    agents: [coder, designer, tester]
  - name: backend
    role: api
    agents: [architect, coder, tester]
  - name: shared
    role: library
    agents: [analyst, coder]

coordination:
  topology: hierarchical
  memory: shared

dependencies:
  - from: frontend
    to: [backend, shared]
```

## Use Cases

### Dependency Updates Across Repos
1. Discover all repos using a specific dependency
2. For each repo, spawn a subagent to update and test
3. Create PRs with tracking issue references
4. Report failures back to the tracking issue

### Security Patch Coordination
1. Scan all repos for vulnerabilities
2. Spawn subagents to patch each affected repo
3. Run security validation tests
4. Create coordinated PRs with urgency labels

### Refactoring Across Services
1. Analyze impact of API/interface changes
2. Create migration guide
3. Spawn subagents per repo to apply changes
4. Run integration tests across all affected services

### Library Version Bump
1. Identify all consumers of a shared library
2. Update import paths if needed
3. Run compatibility tests per consumer
4. Coordinate deployment order

## Synchronization Patterns

### Eventually Consistent (default)
For non-critical updates like documentation, dependencies. Max 5min lag.

### Strong Consistency
For security updates and critical changes. All repos must be in sync.

### Hybrid
Strong consistency for security, eventual for docs and non-critical deps.

## Monitoring

### Health Checks
```bash
# Check connectivity to all repos
gh repo list org --json name --jq '.[].name' | while read repo; do
  gh api repos/org/$repo --jq '.name' 2>/dev/null || echo "FAIL: $repo"
done
```

### Dependency Graph
Use `exec` to generate and visualize repo dependency relationships.

## Tools Used
- **exec**: `gh` CLI for all GitHub operations, cloning, testing
- **subagents (sessions_spawn)**: One per repo for parallel operations
- **read/write/edit**: Modify files in cloned repos
- **message**: Notify teams of cross-repo operation status

## Best Practices

1. **Always create a tracking issue** before starting cross-repo operations
2. **Use `--depth=1` clones** for speed
3. **Test before PR** — never push untested changes
4. **Reference tracking issue** in every PR body
5. **Report failures immediately** as issue comments
6. **Use consistent branch naming** across repos (e.g., `chore/update-x-20240115`)
