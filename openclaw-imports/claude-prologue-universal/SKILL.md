---
name: claude-prologue-universal
description: MCP server auto-discovery, installation, and health monitoring — find, evaluate, and manage MCP servers with quality scoring across all AI platforms.
---

# Prologue Universal — MCP Server Manager

Advanced MCP auto-discovery and installation system with real-time health monitoring, quality scoring, and universal platform support.

## When to Use
- Discovering MCP servers for specific use cases
- Evaluating MCP server quality and compatibility
- Installing and configuring MCP servers
- Monitoring MCP server health and performance
- Managing MCP server ecosystem across platforms

## Quality Scoring Formula

```
score = agentic_potential × 0.4 + stars/1000 × 0.3 + quality × 0.2 + relevance × 0.1
```

## Core Workflow

### 1. Smart Discovery

Use `web_search` to find MCP servers:

```
Search for: "MCP server [use case] 2024"
Search for: "Model Context Protocol [domain] integration"
Search for: "MCP server [category] github"
```

### 2. Quality Evaluation

For each discovered server, evaluate:
- **Agentic Potential**: Can it chain actions? Maintain state? Handle errors?
- **Community Adoption**: GitHub stars, npm downloads, contributor count
- **Code Quality**: Test coverage, documentation, issue resolution rate
- **Relevance**: How well does it match the use case?

### 3. Installation

Use `exec` to install MCP servers:

```bash
# Install npm-based MCP server
npm install -g @scope/mcp-server-name

# Or add to project
npm install @scope/mcp-server-name --save-dev

# Install from GitHub
npx gh repo clone author/mcp-server
cd mcp-server && npm install && npm run build
```

### 4. Configuration

Add to OpenClaw MCP configuration:
```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["-y", "@scope/mcp-server-name"],
      "env": {
        "API_KEY": "from-env"
      }
    }
  }
}
```

### 5. Health Monitoring

Periodically check server health:
```bash
# Check if server responds
curl -s http://localhost:3000/health

# Check process status
pgrep -f mcp-server-name

# Check resource usage
ps aux | grep mcp-server
```

## Server Categories

| Category | Examples |
|----------|---------|
| Development | Code completion, debugging, testing |
| Data Processing | ETL, analytics, visualization |
| Communication | Email, messaging, notifications |
| File Management | Storage, sync, conversion |
| Web Development | API frameworks, deployment |
| Security | Auth, encryption, scanning |
| AI/ML | Model training, inference |
| Productivity | Task management, automation |
| Database | Management, optimization |
| DevOps | CI/CD, infrastructure |

## Platform Compatibility

| Platform | Support Level |
|----------|--------------|
| OpenClaw (ClaudeX) | ✅ Full — native MCP integration |
| Claude Code | ✅ Full — native MCP integration |
| Gemini CLI | ✅ Good — command-line support |
| OpenAI Codex | ⚠️ Partial — basic compatibility |
| Other platforms | ⚠️ Varies — check per server |

## Discovery Process

### Step-by-Step
1. **Define use case** — What problem needs solving?
2. **Search** — Use `web_search` to find relevant MCP servers
3. **Evaluate** — Score candidates using quality formula
4. **Validate** — Check GitHub repo, issues, documentation
5. **Install** — Use `exec` to install and configure
6. **Test** — Verify server works with a simple request
7. **Monitor** — Set up health checks

### Search Queries
```
"MCP server" + [use case]
"Model Context Protocol" + [domain]
"github.com" + "mcp-server" + [category]
"awesome-mcp-servers"
```

## Security Considerations

- **Verify source** — Only install from trusted repos
- **Check permissions** — Review what the server can access
- **Audit network** — Check what URLs the server contacts
- **Isolate** — Run in sandboxed environment if possible
- **Review code** — Check for suspicious patterns before install

## Health Monitoring

### Checks to Run
- Server process is running
- Server responds to health endpoint
- Response time is acceptable (< 500ms)
- Error rate is low (< 1%)
- Memory usage is stable

### Alerting
- Server down → immediate notification
- High error rate → warning notification
- Slow response → performance alert

## Tools Used
- **web_search**: Discover MCP servers and evaluate quality
- **web_fetch**: Read server documentation and GitHub repos
- **exec**: Install, configure, and monitor MCP servers
- **write**: Create configuration files
- **read**: Analyze server source code for quality evaluation

## Best Practices

1. **Start with high-score servers** — quality formula filters noise
2. **Test before committing** — verify the server works for your use case
3. **Version pin** — lock to specific version to avoid breaking changes
4. **Monitor health** — set up alerts for server downtime
5. **Clean up unused** — remove servers you're not using
