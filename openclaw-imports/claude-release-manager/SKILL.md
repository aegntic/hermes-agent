---
name: claude-release-manager
description: Automated release coordination with subagent orchestration — version management, multi-package releases, testing validation, deployment pipelines, and rollback capabilities.
---

# Release Manager — Coordinated Release Pipelines

Automated release coordination and deployment with subagent orchestration for seamless version management, testing, and deployment across multiple packages.

## When to Use
- Coordinating releases across multiple packages
- Automated version bumping and changelog generation
- Pre-release validation and testing
- Staged deployment with rollback capabilities
- Release documentation and announcements

## Core Workflow

### 1. Release Preparation

Use `exec` with `gh` CLI:

```bash
# Create release branch
git checkout main && git pull
git checkout -b release/v1.0.72

# Get commit history since last tag
LAST_TAG=$(gh release list --limit 1 --json tagName -q '.[0].tagName')
gh api repos/:owner/:repo/compare/${LAST_TAG}...HEAD --jq '.commits[].commit.message'

# Get merged PRs
gh pr list --state merged --base main --json number,title,labels
```

### 2. Version Coordination

Spawn subagents to handle parallel tasks:
- **Version Manager**: Update versions across all packages (semver analysis)
- **QA Engineer**: Run comprehensive test suites
- **Release Reviewer**: Review changes and documentation
- **Documentation Writer**: Generate changelog and release notes

Update version files:
```bash
# For Node.js packages
npm version patch --no-git-tag-version

# For Rust crates
# Update Cargo.toml version field

# For Python
# Update pyproject.toml version field
```

### 3. Validation Pipeline

Run comprehensive checks:
```bash
# Install dependencies
npm install

# Run tests
npm test

# Run linter
npm run lint

# Build
npm run build

# Security audit
npm audit --audit-level=high
```

### 4. Create Release PR

```bash
# Create release PR with full description
gh pr create \
  --title "Release v1.0.72: Feature Summary" \
  --head release/v1.0.72 \
  --base main \
  --body "$(cat release-notes.md)"
```

### 5. Merge and Deploy

```bash
# After review and approval, merge release branch
gh pr merge release/v1.0.72 --squash

# Create GitHub release
gh release create v1.0.72 \
  --title "v1.0.72" \
  --notes-file CHANGELOG.md \
  --target main

# Publish to npm
npm publish
```

## Release Strategies

### Semantic Versioning
- **Major**: Breaking changes or architecture overhauls
- **Minor**: New features, non-breaking changes
- **Patch**: Bug fixes, documentation updates

### Multi-Stage Validation
1. Unit tests — individual package testing
2. Integration tests — cross-package compatibility
3. Performance tests — regression detection
4. Security scan — vulnerability assessment
5. Documentation — accuracy verification

### Rollback Strategy
```bash
# Rollback to previous version
npm unpublish @package/name@1.0.72  # within 72h
# Or
npm deprecate @package/name@1.0.72 "Critical bug, use 1.0.71"

# Git revert
git revert release-v1.0.72
gh release delete v1.0.72
gh release create v1.0.73 --target main --notes "Rollback to v1.0.71"
```

## Release Notes Template

```markdown
## 🚀 Release vX.Y.Z

### 🎯 Highlights
- Key feature summary

### 📦 Package Updates
- **package-a**: vX.Y.Z → vX.Y.Z
- **package-b**: vX.Y.Z → vX.Y.Z

### ✅ Changes
#### Added
- New features

#### Changed
- Modified behavior

#### Fixed
- Bug fixes

### ✅ Validation
- [x] Unit tests: All passing
- [x] Integration tests: Passing
- [x] Lint: Clean
- [x] Build: Successful
- [x] Security audit: No vulnerabilities
```

## CI/CD Integration

```yaml
name: Release Pipeline
on:
  push:
    tags: ['v*']
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - run: npm install && npm test && npm run lint && npm run build
      - run: npm publish
```

## Tools Used
- **exec**: `gh` CLI, `npm`, `git` for all release operations
- **subagents (sessions_spawn)**: Parallel testing, version updates, documentation
- **read/write/edit**: Update version files, changelogs, release notes
- **message**: Notify team of release status

## Best Practices

1. **Always create a release branch** — never release directly from main
2. **Run full test suite** before every release
3. **Generate changelogs automatically** from commit/PR history
4. **Tag releases consistently** — use `v` prefix (v1.0.0)
5. **Document breaking changes** — include migration guides
6. **Test rollback procedure** — verify rollback works before you need it
