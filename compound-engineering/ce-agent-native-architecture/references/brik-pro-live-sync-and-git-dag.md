# Brik Pro - Live Controller Sync & Internal Git DAG (Realized Patterns)

From the session that implemented and shipped VersionHistory + controller parity + repo push.

## Live Controller Sync (Critical for Agentic Loop)

**Problem**: LLM mutates Tool (code + controllers). User drags sliders. Canvas must reflect instantly without full recompile on every tick.

**Solution**:
- Lift `onControllerChange(controllerId, value)` from Editor.
- ControllerPanel calls it on value change (after direct storage.saveTool for structural).
- Editor updates React `tools` state + saves.
- CanvasPanel receives fresh `tool` prop → re-renders the running instance or updates live controller values if the compiled Tool supports mutation.
- Re-init Tool only on code/canvas size change, not value.

Code shape (Editor.tsx):
```ts
async function handleControllerChange(id: string, value: unknown) {
  const updated = tool.controllers.map(c => c.id===id ? {...c, value} : c)
  const next = {...tool, controllers: updated, updatedAt: Date.now()}
  await storage.saveTool(next)
  setTools(...) // triggers re-render of Canvas + ControllerPanel
}
```

Passed to both panels.

**Pitfall avoided**: writing only to storage without lifting state → Canvas shows stale values until page reload.

## Internal Git-Style DAG for Evolving Artifacts

VersionEntry always carries `parentVersionId`.

Auto on LLM actions:
```ts
const latest = (await storage.getVersions(tool.id)).sort(...)[0]
await storage.createVersion({
  ...,
  parentVersionId: latest?.id,
  commitMessage: "AI generation" | "AI iteration"
})
```

Restore:
- Apply snapshot to current Tool
- createVersion with `parentVersionId: restored.id`, message: `Restored from v${v.version}`

Fork:
- Create brand new Tool from snapshot
- createVersion for it with the source version as parent

Modal shows timeline, allows per-version export/restore/fork.

This gives the "agent as creative coder" a real remix lineage without external git.

## Repo Contribution Pattern (Restrictive .gitignore Monorepo)

Root .gitignore: `*` then many `!whitelist` for showcases.

To land brik-pro/:

1. Append whitelist + ignores:
   ```
   !brik-pro/
   !brik-pro/**
   brik-pro/node_modules/
   brik-pro/dist/
   brik-pro/.env*
   brik-pro/*.log
   ```

2. `git add .gitignore brik-pro/`

3. Commit (hooks ran prettier on the tree).

4. `git push`

Same pattern used for 02_Showcase/.

**Lesson**: When root ignores almost everything, the skill must explicitly manage the whitelist before `git add`.

## TS Shape Completeness on Mutation Paths

When constructing Tool on fork/restore always supply:
`isPublished: false, tags: [], authorId: "local"`

Missing fields break the type even if runtime works.

These patterns close the agent-native loop for creative tools: prompt → compiled Tool with live interface → versioned history → export, all local.
