---
name: claude-sync-coordinator
description: Multi-package synchronization and version alignment — coordinate dependencies, documentation, and features across related repositories using subagents and gh CLI.
---

# Sync Coordinator — Cross-Package Synchronization

Multi-package synchronization and version alignment for seamless integration between related packages and repositories.

## When to Use
- Synchronizing dependencies across multiple packages
- Aligning versions in a monorepo or multi-repo setup
- Keeping documentation consistent across projects
- Coordinating feature rollouts across packages
- Resolving cross-package integration issues

## Core Workflow

### 1. Analyze Current State

Use `exec` to read package states:

```bash
# Read package.json from multiple packages
cat packages/core/package.json | jq '.version, .dependencies'
cat packages/cli/package.json | jq '.version, .dependencies'

# Check for version conflicts
for pkg in packages/*/; do
  echo "$pkg: $(cat $pkg/package.json | jq -r '.version')"
done

# Analyze dependency tree
npm ls --json 2>/dev/null | jq '.dependencies'
```

### 2. Dependency Synchronization

Spawn subagents for parallel analysis:
- **Dependency Analyzer**: Map all inter-package dependencies
- **Version Resolver**: Find compatible version combinations
- **Integration Tester**: Validate compatibility after changes
- **Documentation Syncer**: Align docs across packages

### 3. Version Alignment

```bash
# Update version across all packages
# Create sync branch
git checkout -b sync/version-alignment

# Update each package.json
for pkg in packages/*/; do
  # Bump to aligned version
  cd $pkg
  npm version 1.2.0 --no-git-tag-version
  cd -
done

# Update cross-references
# packages/cli depends on packages/core
# Ensure cli's dependency on core matches the new core version
```

### 4. Documentation Synchronization

```bash
# Compare documentation across packages
diff packages/core/README.md packages/cli/README.md

# Sync shared sections (contributing guidelines, API patterns, etc.)
```

### 5. Validation

```bash
# Run integration tests
npm test

# Cross-package compatibility check
npm ls 2>/dev/null

# Lint all packages
for pkg in packages/*/; do
  cd $pkg && npm run lint && cd -
done
```

### 6. Create Sync PR

```bash
gh pr create \
  --title "chore: Synchronize versions and dependencies" \
  --body "## Synchronization Summary
### Version Alignment
- core: 1.1.0 → 1.2.0
- cli: 1.1.0 → 1.2.0

### Dependency Updates
- Shared dependency X: 2.0.0 → 2.1.0

### Validation
- [x] All tests pass
- [x] No version conflicts
- [x] Documentation aligned"
```

## Synchronization Strategies

### Version Alignment
- Align to highest common engine requirement
- Use latest stable for shared dependencies
- Maintain semver compatibility constraints

### Documentation Sync
- Single source of truth for shared concepts
- Package-specific customizations allowed
- Automated validation of doc consistency

### Integration Testing
- Run cross-package tests in parallel
- Validate API contract compatibility
- Check data migration paths

## Configuration

Create `.swarm/sync-config.yml`:

```yaml
version: 1
sync:
  packages:
    - path: packages/core
      role: library
    - path: packages/cli
      role: application
      depends_on: [core]
    - path: packages/web
      role: application
      depends_on: [core]

  versioning:
    strategy: synchronized
    format: "X.Y.Z"

  documentation:
    source_of_truth: packages/core/docs
    sync_sections:
      - CONTRIBUTING.md
      - CODE_OF_CONDUCT.md

  validation:
    pre_sync:
      - npm test
      - npm run lint
    post_sync:
      - npm test
      - npm run type-check
```

## Error Handling

### Version Conflicts
- Detect circular dependencies
- Identify incompatible version ranges
- Suggest resolution (bump, fork, refactor)

### Merge Conflicts
- Use atomic commits per package
- Implement rollback for failed syncs
- Preserve local customizations

### Test Failures
- Stop sync on first failure
- Report affected packages
- Suggest fixes based on error analysis

## Tools Used
- **exec**: npm/git/gh CLI for package management, testing, PRs
- **read**: Read package.json, configs, docs across packages
- **write/edit**: Update versions, dependencies, documentation
- **subagents (sessions_spawn)**: Parallel analysis and testing per package
- **memory_search/memory_get**: Track sync history and patterns

## Best Practices

1. **Sync frequently** — don't let packages drift apart
2. **Test after every sync** — never push unvalidated changes
3. **Document sync decisions** — record why versions were aligned
4. **Use atomic commits** — one logical change per commit
5. **Automate where possible** — scripts for common sync operations
