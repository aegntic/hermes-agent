---
name: claude-code-review-swarm
description: Automated multi-agent code review — deploy specialized subagents for security, performance, architecture, and style review of GitHub pull requests.
---

# Code Review Swarm — Automated Multi-Agent Review

Deploy specialized AI agents to perform comprehensive, intelligent code reviews that go beyond traditional static analysis.

## When to Use
- Reviewing pull requests (especially large or security-sensitive ones)
- Automated code quality enforcement
- Security-critical changes (auth, payments, crypto)
- Performance-sensitive changes (database, API)
- UI/component library changes

## Core Workflow

### 1. Gather PR Context

Use `exec` with `gh` CLI:

```bash
# Get PR details
gh pr view 123 --json files,additions,deletions,title,body,labels

# Get the diff
gh pr diff 123

# Get changed files list
gh pr view 123 --json files --jq '.files[].path'
```

### 2. Spawn Review Subagents

For comprehensive reviews, spawn multiple subagents in parallel:

- **Security Agent**: Checks for OWASP vulnerabilities, secrets, auth issues, CORS misconfigurations
- **Performance Agent**: Analyzes algorithm complexity, query efficiency, memory patterns, bundle size impact
- **Architecture Agent**: Checks SOLID principles, coupling/cohesion, design patterns, circular dependencies
- **Style Agent**: Formatting, naming conventions, documentation standards, error handling

### 3. Post Review Results

Use `exec` with `gh` CLI to post findings:

```bash
# Post review comment
gh pr comment 123 --body "$(cat review-results.md)"

# Request changes for critical issues
gh pr review 123 --request-changes --body "Critical security issues found"

# Approve if all checks pass
gh pr review 123 --approve --body "All review agents passed ✅"
```

### 4. Inline Review Comments

For line-specific feedback:
```bash
gh api repos/:owner/:repo/pulls/123/comments \
  -f path="src/auth.ts" \
  -f line=42 \
  -f body="🔒 Security: Hardcoded secret detected" \
  -f commit_id="$(gh pr view 123 --json headRefOid -q .headRefOid)"
```

## Review Configuration

Create `.github/review-swarm.yml`:

```yaml
version: 1
review:
  auto-trigger: true
  required-agents:
    - security
    - performance
    - style
  optional-agents:
    - architecture
    - accessibility
  thresholds:
    security: block
    performance: warn
    style: suggest
  rules:
    security:
      - no-eval
      - no-hardcoded-secrets
      - proper-auth-checks
    performance:
      - no-n-plus-one
      - efficient-queries
```

## Review Agent Specializations

### Security Agent
- SQL injection, XSS, authentication bypasses
- Authorization flaws, cryptographic weaknesses
- Dependency vulnerabilities (CVE scanning)
- Secret exposure detection
- CORS misconfigurations

### Performance Agent
- Algorithm complexity analysis
- Database query efficiency (N+1 detection)
- Memory allocation patterns
- Cache utilization
- Bundle size impact estimation

### Architecture Agent
- Design pattern adherence
- SOLID principles compliance
- DRY violations
- Separation of concerns
- Circular dependency detection

### Style Agent
- Code formatting consistency
- Naming conventions
- Documentation standards
- Error handling patterns
- Logging standards

## Context-Aware Reviews

### High-Risk File Triggers
When certain paths are changed, automatically include additional review agents:
- `**/auth/**`, `**/payment/**` → Security + Architecture (comprehensive)
- `**/api/**`, `**/database/**` → Performance + Database
- `**/components/**`, `**/styles/**` → Accessibility + Style + i18n

### Review Depth by PR Size
- Small (< 100 lines): Quick review, 2 agents
- Medium (100-500 lines): Standard review, 3 agents
- Large (> 500 lines): Comprehensive review, all agents

## Comment Quality Guidelines

### Template for Issues
```markdown
🔒 **Security Issue: [Type]**
**Severity**: 🔴 Critical / 🟡 High / 🟢 Low
**Description**: [Clear explanation]
**Impact**: [Consequences if not addressed]
**Suggested Fix**:
\`\`\`language
[code example]
\`\`\`
```

### Principles
- Always include actionable suggestions
- Reference relevant documentation
- Provide code examples for fixes
- Maintain constructive tone
- Group related findings

## Tools Used
- **exec**: `gh` CLI for PR operations, diff retrieval, comment posting
- **subagents (sessions_spawn)**: Parallel review agents (security, perf, arch, style)
- **read**: Read source files for deep analysis
- **web_search**: Look up CVEs, security advisories, best practices
- **write**: Generate review reports and changelogs

## Best Practices

1. **Parallelize reviews** — spawn all agents simultaneously for speed
2. **Critical issues block merge** — use `--request-changes` for security
3. **Batch comments** — group findings to avoid notification spam
4. **Learn from history** — track common issues to improve future reviews
5. **Respect thresholds** — security blocks, performance warns, style suggests
