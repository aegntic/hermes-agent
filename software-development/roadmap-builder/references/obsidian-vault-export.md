# Obsidian vault export

Each MCQ lock-in writes under:

```
roadmaps/<slug>/vault/
  00-Index.md
  Stage-<stageId>.md
  Decision-NNN-<decisionId>.md
```

## Frontmatter (decision)

```yaml
type: decision
product: ...
n: 1
decision_id: d_path
key: A
distance: core
stage: brainstorm
tags: [roadmap, decision, core]
```

## Graph edges (wikilinks)

- Prior decisions linked in body
- Impacts → `[[Stage-...]]` or soft decision refs
- Index lists all stages + decisions in time order

## Using 3D in Obsidian

1. Open `vault/` as vault (or folder inside existing vault)
2. Built-in Graph view for 2D
3. Optional: community **3D Graph** plugin for native Obsidian 3D

The in-browser Three.js view and Obsidian graph share the same decision sequence via notes + `session.json` / graph payload.
