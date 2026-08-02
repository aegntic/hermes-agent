---
name: biographical-synthesis
description: Deep multi-source biographical and portfolio synthesis — combine local repos, GitHub org, session history, LLM exports, and conversation databases into a unified timeline, bio, portfolio, psychological assessment, and CV. Class-level skill for career archaeology and narrative synthesis.
category: research
---

# Biographical Synthesis — Multi-Source Career Archaeology

## When to Use
- User asks for "deep understanding of timeline/learning path/interests"
- Building a bio, portfolio, psych assessment, CV, or lifetime timeline from scattered evidence
- Compiling narrative from: local workspaces, GitHub orgs, session DBs, ChatGPT/Claude/Grok exports, conversation archives

## The Method (5-Source Synthesis)

| Source | Tool | What to Extract |
|--------|------|-----------------|
| Local workspaces | `terminal` + `search_files` | Project structure, READMEs, AGENTS.md, package.json, pyproject.toml, specs, docs |
| GitHub org | `gh repo list` + `gh api` | Repo names, descriptions, visibility, update dates, topics |
| Hermes sessions | `session_search` | Query terms: project names, keywords, decisions, patterns, user directives |
| LLM exports | `unzip -p` + python | Conversation titles, topics, project references, code snippets |
| Conversation DB | `session_search` (profile-specific) | Cross-session patterns, recurring themes, corrections, preferences |

## Output Artifacts (Standard Template)

1. **Galaxy-Brain Bio** (<150 chars) — one-liner that makes elite teams jealous
2. **Elite Bio Lines** (10 ranked) — signal-dense alternatives for different contexts
3. **Portfolio Table** — chronological projects with stack, innovation, status
4. **Psychological Assessment** — drives, cognitive style, comm patterns, behavioral patterns
5. **Technical CV** — competencies with evidence, achievements with dates
6. **Lifetime Timeline** — linear map with inflection points and achievements

## Process Checklist

- [ ] Enumerate all workspaces (01_Laboratory, 02_Showcase, 03_Vault, etc.)
- [ ] List all GitHub repos in target org(s) with descriptions
- [ ] Search sessions for each major project keyword
- [ ] Extract conversation titles from available exports
- [ ] Identify phase transitions (inflection points)
- [ ] Map achievements to timeline linearly
- [ ] Synthesize psychological profile from behavioral evidence
- [ ] Write all six artifacts in standard format

## Ponytail Notes

- **Lazy path**: If only 1-2 sources available, produce what you can with a "Sources: X of 5" disclaimer
- **Skip**: Don't re-read files you've already read this session — use context
- **Reuse**: `session_search` with boolean queries (`aegntic OR insidher OR vibe-trading`) beats multiple narrow searches
- **One-liner bio**: Write it last, after full synthesis — it's the compression test

## Common Pitfalls

- Treating session summaries as ground truth (they're compressed, lossy) — prefer raw messages
- Missing private repos (need auth) — note gaps explicitly
- Conflating "project exists" with "project mattered" — weight by commits, docs, checkpoints
- Forgetting the user's stated preferences (caveman monitoring, no em-dashes, ponytail lite, aesthetic standards)

## Related Skills

- `cognitive-os-global` — for extracting cognitive architecture preferences
- `compound-engineering/ce-brainstorm` — for ideation phase if user wants future projects too
- `hermes-agent` — for session DB queries
- `aegntic-portfolio` — for visual portfolio generation from synthesis output