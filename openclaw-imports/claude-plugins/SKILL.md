---
name: claude-plugins
description: Plugin development and deployment lifecycle — create, compile, publish npm packages with automated GitHub integration, press releases, and blog generation.
---

# Plugins Management System

Interactive plugin development and deployment platform with automated compilation, GitHub publishing, press release generation, and blog creation.

## When to Use
- Creating new plugins/packages
- Compiling and building existing plugins
- Publishing to npm and GitHub
- Generating press releases for releases
- Creating blog posts for plugin launches

## Core Workflow

### Phase 1: Plugin Creation

Use `exec` to scaffold new plugins:

```bash
# Create plugin directory
mkdir -p my-plugin/src my-plugin/tests my-plugin/docs

# Initialize package.json
cat > my-plugin/package.json << 'EOF'
{
  "name": "@aegntic/my-plugin",
  "version": "1.0.0",
  "description": "Plugin description",
  "main": "dist/index.js",
  "types": "dist/index.d.ts",
  "scripts": {
    "build": "tsc",
    "test": "vitest",
    "lint": "eslint src/",
    "publish": "npm publish"
  }
}
EOF
```

### Phase 2: Implementation

Use `write` to create:
- `src/index.ts` — main implementation
- `src/types.ts` — type definitions
- `tests/index.test.ts` — unit tests
- `docs/README.md` — documentation
- `tsconfig.json` — TypeScript config

### Phase 3: Compilation & Validation

```bash
# Compile TypeScript
cd my-plugin && npm run build

# Run tests
npm test

# Lint check
npm run lint

# Type check
npx tsc --noEmit
```

### Phase 4: GitHub Integration

```bash
# Create GitHub repo
gh repo create aegntic/my-plugin --public --clone

# Push initial code
cd my-plugin
git add . && git commit -m "feat: Initial plugin scaffold"
git push -u origin main

# Create feature branch
git checkout -b feature/my-feature
# Develop, test, commit
git push origin feature/my-feature
gh pr create --title "Add feature" --body "Implementation details..."
```

### Phase 5: Publishing

```bash
# Pre-publish validation
npm run build && npm test && npm run lint

# Publish to npm
npm publish

# Create GitHub release
gh release create v1.0.0 --title "v1.0.0" --notes "Initial release"

# Publish to GitHub Packages (optional)
npm publish --registry=https://npm.pkg.github.com
```

## Plugin Categories

| Category | Examples |
|----------|---------|
| Content Creation | YouTube tools, social media, video processing |
| Development Tools | Code generation, debugging, refactoring |
| Marketing | SEO, analytics, campaign management |
| System Integration | API tools, MCP servers, webhooks |
| Visual Interface | UI components, themes, design systems |
| Data Processing | Analytics pipelines, data transformation |

## Press Release Template

```markdown
# FOR IMMEDIATE RELEASE
## [Plugin Name] — [Key Benefit]

**[Date]** — Today announces the release of [Plugin Name], a [category] tool that [main benefit].

### Key Features
- **[Feature 1]**: [Benefit]
- **[Feature 2]**: [Benefit]
- **[Feature 3]**: [Benefit]

### Availability
Available as npm package: `npm install @aegntic/plugin-name`

### About
Built with performance and developer experience in mind.
```

## Blog Post Template

```markdown
# How [Plugin Name] Transforms [Use Case]

## Introduction
[Problem statement and context]

## Solution Overview
[Plugin capabilities and approach]

## Technical Deep Dive
[Implementation details]

## Getting Started
\`\`\`bash
npm install @aegntic/plugin-name
\`\`\`

## Roadmap
[Future development plans]
```

## Quick Start Examples

### Create YouTube Plugin
```
1. Scaffold plugin directory with package.json
2. Implement video analysis in src/index.ts
3. Write tests for core functionality
4. Build and validate
5. Push to GitHub
6. Publish to npm
7. Generate press release and blog post
```

### Full Release Cycle
```
1. Create → Scaffold and implement
2. Compile → Build, test, lint, type-check
3. Push → GitHub repo creation and PR management
4. Publish → npm and GitHub Packages deployment
5. Announce → Press release and blog post generation
```

## Tools Used
- **exec**: npm/gh CLI for building, testing, publishing, GitHub operations
- **write**: Create plugin files, configs, templates
- **edit**: Modify existing plugin code
- **read**: Analyze existing codebases
- **web_search**: Research similar plugins, best practices
- **image_generate**: Create assets for press releases

## Best Practices

1. **Semantic versioning** — always follow semver strictly
2. **Pre-publish validation** — build, test, lint before every publish
3. **Documentation first** — README must be complete before publishing
4. **Security scanning** — run `npm audit` before publish
5. **Changelog maintenance** — document every change
