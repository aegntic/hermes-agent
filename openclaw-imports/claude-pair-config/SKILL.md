---
name: claude-pair-config
description: Configure pair programming sessions — modes, verification thresholds, testing frameworks, agent profiles, quality gates, and language-specific settings.
---

# Pair Programming — Configuration

Complete configuration guide for pair programming sessions including modes, quality thresholds, testing, and agent profiles.

## When to Use
- Setting up pair programming defaults
- Creating session profiles for common scenarios
- Configuring quality gates and verification
- Setting up language-specific toolchains
- Managing agent expertise and personality

## Configuration Structure

### Main Config File
Store in `.openclaw/pair-config.json` or workspace:

```json
{
  "pair": {
    "enabled": true,
    "defaultMode": "switch",
    "defaultAgent": "senior-dev",
    "language": "typescript"
  }
}
```

### Complete Configuration

```json
{
  "general": {
    "enabled": true,
    "defaultMode": "switch",
    "defaultAgent": "senior-dev",
    "language": "typescript",
    "theme": "dark"
  },
  "modes": {
    "driver": {
      "suggestions": true,
      "realTimeReview": true
    },
    "navigator": {
      "codeGeneration": true,
      "explanations": true
    },
    "switch": {
      "interval": "10m",
      "warning": "30s",
      "autoSwitch": true
    }
  },
  "verification": {
    "enabled": true,
    "threshold": 0.95,
    "autoRollback": true,
    "preCommitCheck": true
  },
  "testing": {
    "enabled": true,
    "autoRun": true,
    "framework": "vitest",
    "onSave": true,
    "coverage": {
      "minimum": 80,
      "enforce": true
    }
  },
  "review": {
    "enabled": true,
    "continuous": true,
    "security": true,
    "performance": true,
    "style": true
  },
  "quality": {
    "linting": {
      "enabled": true,
      "autoFix": true
    },
    "formatting": {
      "enabled": true,
      "autoFormat": true
    }
  }
}
```

## Agent Profiles

### Built-in Agents

| Agent | Expertise | Style |
|-------|-----------|-------|
| `senior-dev` | Architecture, patterns, optimization | Thorough, strict review |
| `tdd-specialist` | Testing, mocks, coverage | Test-first, comprehensive |
| `debugger-expert` | Debugging, profiling, tracing | Analytical, focused |
| `junior-dev` | Learning, basics, documentation | Questioning, educational |

### Custom Agents

```json
{
  "customAgents": [
    {
      "id": "security-expert",
      "name": "Security Specialist",
      "expertise": ["security", "cryptography", "vulnerabilities"],
      "reviewLevel": "strict",
      "focus": "Security vulnerabilities and best practices"
    }
  ]
}
```

## Session Profiles

### Pre-built Profiles

**Refactoring Profile:**
```json
{
  "mode": "driver",
  "verification": { "enabled": true, "threshold": 0.98 },
  "focus": "refactor",
  "review": { "continuous": true, "performance": true }
}
```

**Debugging Profile:**
```json
{
  "mode": "navigator",
  "agent": "debugger-expert",
  "testing": { "enabled": true, "autoRun": false },
  "focus": "debug"
}
```

**TDD Profile:**
```json
{
  "mode": "driver",
  "agent": "tdd-specialist",
  "testing": { "enabled": true, "autoRun": true, "onSave": true },
  "focus": "test",
  "verification": { "threshold": 0.95 }
}
```

## Quality Thresholds

| Metric | Error | Warning | Success |
|--------|-------|---------|---------|
| Verification Score | < 0.90 | < 0.95 | ≥ 0.98 |
| Test Coverage | < 70% | < 80% | ≥ 90% |
| Complexity | > 15 | > 10 | ≤ 5 |

## Language-Specific Settings

### TypeScript
```json
{
  "language": "typescript",
  "framework": "react",
  "linter": "eslint",
  "formatter": "prettier",
  "testRunner": "vitest",
  "typeChecker": "tsc"
}
```

### Python
```json
{
  "language": "python",
  "version": "3.11",
  "linter": "pylint",
  "formatter": "black",
  "testRunner": "pytest",
  "typeChecker": "mypy"
}
```

### Rust
```json
{
  "language": "rust",
  "linter": "clippy",
  "formatter": "rustfmt",
  "testRunner": "cargo test"
}
```

## Configuration Priority

1. Session arguments (highest)
2. Environment variables
3. Project config (`.openclaw/pair-config.json`)
4. User config (`~/.openclaw/pair-config.json`)
5. Built-in defaults (lowest)

## Tools Used
- **read**: Load existing configuration files
- **write/edit**: Create and update configuration
- **exec**: Validate configuration, run linting/formatting tools

## Best Practices

1. **Start with defaults** — customize based on experience
2. **Version control config** — commit project-specific settings
3. **Create profiles** — for recurring session types
4. **Review thresholds** — adjust based on project maturity
5. **Test config** — verify settings work before long sessions
