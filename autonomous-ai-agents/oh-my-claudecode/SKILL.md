---
name: oh-my-claudecode
description: Enhancement framework for Claude Code with patterns, configs, and optimizations adaptable to Hermes.
version: 1.0.0
category: autonomous-ai-agents
---

# oh-my-claudecode — Agent Enhancement Framework

A collection of patterns, configurations, and optimizations for Claude Code. Many patterns are adaptable to Hermes Agent.

## Install

```bash
npm i -g oh-my-claude-sisyphus
```

CLI commands available as `omc` after install.

## Key Patterns to Adopt

### 1. Token Budget Awareness
Track token usage per task. Budget context for planning vs execution vs verification.

### 2. Incremental Verification
Run type checks and lints after every 2-3 file edits, not just at the end.

### 3. Context Hygiene
Clean stale context between phases. Re-read files before editing if session is long.

### 4. Structured Output
Use consistent formatting for status updates, error reports, and task completion.

### 5. Error Recovery Patterns
When a tool fails:
- Read the error carefully
- Identify the specific cause
- Fix only that cause
- Re-run the exact command that failed

## Useful Commands

```bash
omc init          # Initialize configuration
omc config        # View/edit settings
omc doctor        # Health check on setup
```

## Adapting for Hermes

The patterns map directly to Hermes skill authoring:
- Token budget → respect context window limits in skill instructions
- Incremental verification → include verification steps in every skill
- Context hygiene → skills should tell agents to re-read before editing
- Error recovery → skills should include common failure modes and fixes

## Links

- Repo: https://github.com/Yeachan-Heo/oh-my-claudecode
- Local: /home/ae/AE/01_Laboratory/vendor-tools/oh-my-claudecode
- Skills dir: /home/ae/.hermes/skills/autonomous-ai-agents/oh-my-claudecode/SKILL.md https://github.com/Yeachan-Heo/oh-my-claudecode
- npm: https://www.npmjs.com/package/oh-my-claude-sisyphus
