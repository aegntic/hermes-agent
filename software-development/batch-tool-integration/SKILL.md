---
name: batch-tool-integration
description: Clone, analyze, and integrate multiple GitHub repos/tools into Hermes skills in parallel. Use when the user shares a list of tools, repos, or YouTube videos mentioning tools that should become Hermes skills.
version: 1.0.0
category: software-development
---

# Batch Tool Integration

Rapid parallel integration of multiple tools/repos into Hermes skills. Use when the user says things like "install all of these," "integrate these plugins," or shares a list of GitHub repos/tools to turn into skills.

## Trigger

- User shares a list of GitHub repos or tool names to integrate
- User says "integrate all of these" or "pull these tools in"
- Output from a YouTube/content batch analysis yields a list of actionable tools/repos

## Workflow

### 1. Collect repos

Extract the GitHub repo URLs or org/repo names from whatever source the user provides. Deduplicate.

### 2. Clone in parallel

Use background terminals to clone all repos simultaneously:

```python
from hermes_tools import terminal
sessions = []
for repo_url in repos:
    r = terminal(f"cd /tmp && git clone --depth 1 {repo_url}", background=True)
    sessions.append(r)
```

Wait for all to complete, then verify:
```bash
for dir in repo1 repo2 repo3; do
  [ -d "/tmp/$dir" ] && echo "OK: $dir" || echo "MISSING: $dir"
done
```

### 3. Analyze each repo

For each cloned repo, extract:
- README (install instructions, usage, key features)
- Key files (SKILL.md, package.json, pyproject.toml, config files)
- Install command (pip install, npm install, npx, cargo, brew)

### 4. Create skills

For each tool, create a Hermes skill at the appropriate category path:

```
~/.hermes/skills/<category>/<tool-name>/SKILL.md
```

Skill structure:
```yaml
---
name: tool-name
description: One-line description of what the tool does and when to use it.
version: 1.0.0
category: <category>
---
```

Body should include:
- What the tool does (2-3 sentences)
- Install command
- Key usage patterns (3-5 examples)
- Integration points for Hermes
- Links (repo, docs, PyPI/npm)

### 5. Verify

```bash
for skill in tool1 tool2 tool3; do
  f=$(find ~/.hermes/skills -name "SKILL.md" -path "*${skill}*" | head -1)
  [ -n "$f" ] && echo "OK: $f" || echo "MISSING: $skill"
done
```

## Category mapping

| Tool type | Category |
|-----------|----------|
| AI agent framework/plugin | autonomous-ai-agents |
| Dev tool, build system | software-development |
| Research, search, analysis | research |
| Creative/media generation | creative |
| Deployment, ops | devops |
| MCP server/client | mcp |
| Data/ML tool | mlops |

## Speed tips

- Clone with `--depth 1` — we only need the latest state
- Use `execute_code` to batch all skill creation in one script with 6 `write_file` calls
- Repos cloned to `/tmp/` are disposable — reference them, don't preserve them
- If a repo's README is insufficient, check for `docs/` directory or `examples/` folder

## When NOT to use

- Single tool integration — just clone and create the skill directly
- Tools that need compilation/testing before skill creation
- When the user just wants to know about tools, not integrate them
