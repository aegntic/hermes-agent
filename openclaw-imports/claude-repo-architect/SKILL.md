---
name: claude-repo-architect
description: Repository structure optimization and multi-repo management — analyze, optimize, and template project architecture using subagents for scalable development workflows.
---

# Repository Architect — Structure Optimization

Repository structure optimization and multi-repo management for scalable project architecture and development workflows.

## When to Use
- Analyzing and optimizing repository structure
- Creating standardized project templates
- Coordinating architecture across multiple repos
- Setting up monorepo or multi-repo patterns
- Establishing best practices for new projects

## Core Workflow

### 1. Repository Structure Analysis

Use `exec` to analyze current structure:

```bash
# List directory tree
find . -maxdepth 3 -type f -o -type d | head -100

# Analyze package dependencies
cat package.json | jq '.dependencies, .devDependencies'

# Check for standard files
ls -la .github/ .gitignore .editorconfig .eslintrc* tsconfig.json README.md

# Get repo details via gh
gh repo view --json name,description,languages,defaultBranch
```

Use `read` to examine key files for patterns.

### 2. Architecture Optimization

Spawn subagents for parallel analysis:
- **Structure Analyzer**: Evaluate directory organization and separation of concerns
- **Dependency Analyst**: Map inter-package dependencies and circular imports
- **Best Practices Researcher**: Compare against industry standards
- **Documentation Reviewer**: Check architecture documentation completeness

### 3. Template Creation

Use `write` to create standardized templates:

```
project-template/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml
│   │   └── release.yml
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── src/
│   ├── index.ts
│   ├── types.ts
│   └── utils.ts
├── tests/
│   └── index.test.ts
├── docs/
│   ├── ARCHITECTURE.md
│   └── API.md
├── package.json
├── tsconfig.json
├── .eslintrc.json
├── .gitignore
└── README.md
```

### 4. Multi-Repo Coordination

Use `exec` with `gh` CLI to manage across repos:

```bash
# Search related repos
gh search repos "user:aegntic" --sort updated

# Create standardized template repo
gh repo create aegntic/project-template --public

# Push template structure
gh repo clone aegntic/project-template /tmp/template
cd /tmp/template
# ... write template files ...
git add . && git commit -m "feat: Create project template"
git push origin main
```

## Architecture Patterns

### Monorepo Structure
```
monorepo/
├── packages/
│   ├── core/
│   ├── cli/
│   └── shared/
├── tools/
│   ├── build/
│   └── test/
├── docs/
└── .github/
```

### Multi-Repo with Shared Configs
```
repo-core/       → shared library
repo-cli/        → CLI tool (depends on core)
repo-web/        → web app (depends on core)
repo-docs/       → documentation
```

### Standard File Requirements
Every repo should have:
- `.gitignore` — appropriate for language/framework
- `.editorconfig` — consistent formatting
- `README.md` — clear project description and setup
- `LICENSE` — open source license
- `CONTRIBUTING.md` — contribution guidelines
- `.github/` — CI/CD, issue templates, PR templates

## Architecture Patterns Reference

### Integration Pattern
Define clear package roles and communication protocols:
- **Core library**: Shared types, utilities, interfaces
- **CLI tool**: Command-line interface consuming core
- **Web app**: Frontend consuming core API
- Communication: REST API, gRPC, or message queue

### Dependency Management
- Pin exact versions for production
- Use ranges for dev dependencies
- Regularly audit with `npm audit` / `cargo audit`
- Maintain a shared dependency policy across repos

## Health Metrics

Track repository architecture health:
- Structure consistency score (standard files present?)
- Documentation coverage (README, ARCHITECTURE, API docs?)
- Dependency freshness (outdated/vulnerable packages?)
- Test coverage percentage
- CI/CD pipeline status

## Tools Used
- **exec**: `gh` CLI, directory analysis, dependency checks
- **read**: Examine existing codebase structure and patterns
- **write/edit**: Create templates, update configs
- **subagents (sessions_spawn)**: Parallel analysis across repos
- **web_search**: Research architecture best practices

## Best Practices

1. **Consistent structure** — same directory layout across repos
2. **Standard files** — every repo gets .gitignore, README, LICENSE
3. **Clear separation** — src/, tests/, docs/ always separate
4. **Document architecture** — ARCHITECTURE.md in every project
5. **Automate validation** — CI checks for structure compliance
