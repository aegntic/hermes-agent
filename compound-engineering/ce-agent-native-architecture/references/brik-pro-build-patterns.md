# Brik Pro Build Patterns (Implementation)

Condensed lessons from building the local-first React + IndexedDB + LLM-powered canvas editor with git versioning.

## Core Runtime Pattern
- Tool = { code: string (executable JS module), controllers: Controller[], canvasW/H, version, chatHistory, versions[] }
- Runtime: `compileTool(code)` → class with `init()` + `render(ts)` 
- Pass current `controllers` object at construction; mutate values for live updates where possible.
- CanvasPanel: set size, new ToolClass(canvas, controllers), await init(), requestAnimationFrame loop.
- Re-init on tool/code change (cheap for small tools); avoid on every slider tick.

## Controller Sync (React + Storage)
- ControllerPanel owns structural edits (add/delete/rename) → direct storage.saveTool + local list update.
- Value changes: `onControllerChange(id, value)` lifted to parent → update React state + saveTool.
- Always re-render Canvas with fresh tool prop after value change.
- Pitfall: direct storage writes without state lift → stale UI until reload. Fix: always notify parent for values.

## Git-Style Versioning
- VersionEntry: { id, toolId, version, code, controllers, canvasW/H, description, createdAt, authorId, parentVersionId?, commitMessage? }
- On every LLM generate/iterate: load latest versions, pick most recent as parentVersionId, createVersion(full entry).
- Restore: load version snapshot into current tool, bump version, create new VersionEntry with parent=restored.id + "Restored from vX".
- Fork: new Tool from version snapshot + initial VersionEntry with parent.
- UI: sortable timeline in modal, preview code snippet on select, export per-version JSON.
- Persistence: every createVersion + saveTool. No separate "commit" button needed if LLM changes auto-version.

## Persistence & Hydration
- idb via 'idb' lib for tools, versions, projects, chat, settings, gallery.
- On load: getAllTools(), pick first or create; loadVersions(toolId) on active change.
- Tool shape drift: always include `isPublished, tags, authorId` when constructing (even defaults) to satisfy TS on fork/restore.
- Versions stored separately, queried by 'by-tool' index, sorted client-side by createdAt desc for history.

## LLM Tool Generation
- Two flows: generate (prompt → new Tool spec + code + controllers) and iterate (prompt + existing code/controllers + history).
- After success: apply to tool, saveTool, createVersion (with parent), append to chatHistory.
- Error path: append error message to chat, keep prior state.
- Local-first: Ollama/LM Studio or BYO key; no server state.

## Export (Free, Local)
- Image: find canvas[data-tool-id], scale via offscreen, toDataURL/blob.
- Video: canvas-recorder or frame capture + WebM/MP4 mux.
- Code: bundle minimal runtime + current controllers baked in → single HTML.
- Embed: iframe snippet.
- No html2canvas required for basic canvas snapshot.

## UI Architecture (Minimal)
- Split resizable panels (left chat, center canvas, right controllers) via drag handles.
- TopBar: tool tabs (name + vX), New, Export menu, History (git), Settings.
- History modal: list with restore/fork/export, parent indicator, code preview.
- Controllers: sectioned, live inputs, edit mode for meta (no full controller editor in v1).
- Theme: dark (#0a0a0a bg, #111 panels, #222 borders, #8b5cf6 accent).

## Build/Debug Traps & Fixes
- npm global prefix pollution: rm -rf node_modules package-lock, `npm install` in project dir (or temporary .npmrc with prefix).
- @types/react etc: explicit `--save-dev` after Vite setup; sometimes needs clean reinstall.
- TS: missing Tool fields (isPublished/tags/authorId) on constructed objects; optional fields in VersionEntry for parent.
- Canvas recompile cost: guard useEffect deps tightly.
- Controller live update: lift via prop, not just storage.
- Patch tool limits on large files: prefer targeted python/sed or re-read + write_file over repeated patch when context stale.
- Always re-tsc after edits; build to verify (vite build succeeds with ~200kB bundle).

## Data Model (Realized)
Project (optional grouping) > Tools (with embedded current state) > Versions (full snapshots + parent links) > Chat per tool.

## Next Evolution Hooks (from session)
- Manual checkpoint button (beyond auto LLM versions).
- Branch visualization (beyond linear parent).
- Shader/GLSL controller type + editor pane.
- Local gallery from tools + versions (save current as template).
- Multi-tool composition in one canvas.

These patterns make the "agent as creative coder" concrete: prompt → executable tool with controllable interface → versioned lineage → export, all client-side.