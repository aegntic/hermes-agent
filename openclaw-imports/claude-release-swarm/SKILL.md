---
name: claude-release-swarm
description: Intelligent release automation — orchestrate complex software releases using subagent swarms for changelog generation, versioning, multi-platform deployment, and rollback management.
---

# Release Swarm — Intelligent Release Automation

Orchestrate complex software releases using AI swarms that handle everything from changelog generation to multi-platform deployment.

## When to Use
- Planning and executing software releases
- Multi-package version coordination
- Automated changelog generation
- Progressive deployment and rollback
- Hotfix automation

## Core Workflow

### 1. Release Planning

Use `gh` CLI and `exec` to gather release context:

```bash
# Get commit history since last release
LAST_TAG=$(gh release list --limit 1 --json tagName -q '.[0].tagName')
gh api repos/:owner/:repo/compare/${LAST_TAG}...HEAD --jq '.commits'

# Get merged PRs since last release
gh pr list --state merged --base main --json number,title,labels,mergedAt
```

Then use subagents to:
- Analyze commits for breaking changes
- Suggest next semantic version
- Generate categorized changelog
- Create release timeline

### 2. Automated Versioning

Spawn a subagent to analyze changes and suggest version bump:
- Parse commit messages for conventional commit prefixes (`feat:`, `fix:`, `BREAKING CHANGE:`)
- Detect breaking API changes
- Validate version constraints
- Update version in package.json / Cargo.toml / pyproject.toml

### 3. Release Orchestration

Use `exec` with `gh` CLI to:
```bash
# Generate changelog from PRs
# Create release draft
gh release create v2.0.0 --draft --title "Release v2.0.0" --notes-file CHANGELOG.md --target main

# Publish after validation
gh release edit v2.0.0 --draft=false

# Create announcement
gh issue create --title "🎉 Released v2.0.0" --label "announcement,release"
```

### 4. Build & Deploy

Spawn subagents for parallel tasks:
- **Build agent**: Compile for multiple platforms/architectures
- **Test agent**: Run unit, integration, e2e, and performance suites
- **Deploy agent**: Multi-target deployment (npm, Docker, GitHub Releases, S3)

## Configuration

Create `.github/release-swarm.yml`:

```yaml
version: 1
release:
  versioning:
    strategy: semantic
    breaking-keywords: ["BREAKING", "!"]
  changelog:
    sections:
      - title: "🚀 Features"
        labels: ["feature", "enhancement"]
      - title: "🐛 Bug Fixes"
        labels: ["bug", "fix"]
  artifacts:
    - name: npm-package
      build: npm run build
      publish: npm publish
  deployment:
    environments:
      - name: staging
        auto-deploy: true
      - name: production
        approval-required: true
        rollback-enabled: true
```

## Advanced Features

### Progressive Deployment
Use staged rollout with monitoring:
1. Canary (5%, 1h) — monitor error rate and latency
2. Partial (25%, 4h) — run automated tests
3. Full (100%, approval required)

### Multi-Repo Releases
Coordinate releases across related repositories. Spawn a subagent per repo to:
- Update versions
- Run tests
- Create PRs
- Track cross-repo compatibility

### Hotfix Automation
1. Spawn a focused subagent for the hotfix
2. Cherry-pick necessary commits
3. Run expedited test suite
4. Deploy with fast-track process
5. Notify all stakeholders

### Release Validation
Pre-release checks to run via `exec`:
- Version conflict detection
- Dependency compatibility
- API breaking change analysis
- Security vulnerability scanning
- Performance regression testing

## Monitoring & Rollback

### Post-Release Monitoring
Use `exec` to monitor release health:
```bash
# Monitor error rates, latency, throughput
# Set alert thresholds
# Track adoption metrics
```

### Automated Rollback
Configure triggers:
- Error rate > 5%
- Latency p99 > 1000ms
- Availability < 99.9%

Rollback via `exec`:
```bash
gh release edit v2.0.0 --draft=true  # unpublish
# Deploy previous stable version
```

## Tools Used
- **exec**: Run `gh` CLI commands for GitHub operations
- **exec**: Run build, test, and deploy scripts
- **subagents (sessions_spawn)**: Parallel build, test, and deploy tasks
- **read/write/edit**: Update changelogs, version files, release notes
- **message**: Notify team of release status

## Release Notes Template

```markdown
# Release vX.Y.Z

## 🎉 Highlights
- Major feature summary

## 🚀 Features
### Feature Name (#PR)
Description...

## 🐛 Bug Fixes
### Fixed issue (#PR)
Description...

## 💥 Breaking Changes
### API change
- Before: old
- After: new
- Migration: instructions

## 📈 Performance
- Metric improvements

## 🙏 Contributors
Thanks to contributors!
```
