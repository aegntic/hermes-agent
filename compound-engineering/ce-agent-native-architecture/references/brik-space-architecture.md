<overview>
Research notes and architecture patterns from analyzing brik.space (agentic design platform for generative visual tools). Used as reference for building Brik Pro - a local-first, no-credit-limit pro version.

**Implementation reference:** `references/brik-pro-build-patterns.md` (canvas runtime, git parent versions, controller state lifting, persistence shapes, LLM flows, export pipeline, and debug patterns from the actual build).
</overview>

## Brik.space Architecture Analysis

### Core Product
- **Agentic design platform** with "creative director mindset"
- Two-agent system: Art Director (interprets vision) + Creative Coder (generates code)
- Tools = reusable design systems with controllers (sliders, toggles, dropdowns, colors, files)
- Assets = single outputs from tools with specific parameter values

### Two Entry Points
1. **Generate Tool** - Natural language prompt → working Tool with controllers
2. **Generate Asset** - Use existing Tool from gallery → adjust parameters → export

### Editor Layout (Three Panels)
- **Left**: Chat console (Art Director + Creative Coder agents)
- **Center**: Live Canvas (real-time preview, interactive)
- **Right**: Controllers panel (collapsible sections, editable labels/ranges/order)

### Controller System
Types: slider, toggle, dropdown, color, text, file, button, number
- Each maps to visual/behavioral property
- Edit mode: rename, reorder, adjust ranges, add/remove
- Controllers define the "interface" for collaborators/clients

### Export Formats (Production-Ready)
- Image: PNG/JPEG, 1-5x scale, transparent background option
- Video: MP4/WebM, adjustable duration/FPS/quality
- Code: Self-contained HTML with baked-in values (paid)
- Embed: iframe for live tools on external sites (paid)

### Technical Stack
- Base44 platform (backend)
- Canvas 2D / WebGL for rendering
- GLSL shaders as template strings
- IndexedDB for local storage
- Web Audio API for audio-reactive tools

### Key Differentiators from Traditional Tools
- **Systems-first**: Define behavior once, generate infinite variations
- **Behavior vs Aesthetic separation**: Rules vs visual skin
- **Remix lineage**: Tools trace back to originals
- **Community gallery**: Shared ecosystem
- **No code required**: Prompt → working tool

### Pricing Model (Brik Pro avoids all limits)
- Free: 80 credits/month, 30/day, watermarked exports
- Standard ($12/mo): 240 credits, no daily limit, code/embed export
- Pro ($40/mo): 1000 credits, lowest cost/credit

## Brik Pro Architecture (Target)

### Core Principles
1. **Local-first**: Everything runs in browser, IndexedDB storage
2. **No credit limits**: Local LLM (Ollama/LM Studio) or BYO API key
3. **Git-based versioning**: Full history, branching, rollback
4. **Code export always free**: Self-contained HTML, no vendor lock-in
5. **Shader/GLSL editor**: Advanced visual effects
6. **Project workspace**: Multi-tool projects, shared assets

### Technical Stack
- React 18 + TypeScript + Vite
- Zustand for state
- idb (IndexedDB wrapper)
- Canvas 2D / WebGL / Three.js for rendering
- html2canvas + canvas-recorder for export
- Ollama / LM Studio / OpenAI-compatible APIs for LLM

### Data Model
```
Project
  └── Tools[]
        ├── code: string (TypeScript module)
        ├── controllers: Controller[]
        ├── canvasSize: {w, h}
        ├── version: number
        ├── chatHistory: Message[]
        └── versions: VersionEntry[]
```

### LLM Integration
- System prompt encodes Tool class contract
- Two-phase: Generate → Iterate via chat
- Controller extraction from code analysis
- Streaming responses for UX

### Export Pipeline
1. Snapshot canvas state
2. For code: bundle Tool + controllers + runtime → single HTML
3. For video: record canvas frames → WebM/MP4
4. For embed: generate iframe snippet with CDN-hosted tool

### Advanced Features (Beyond Brik)
- Shader playground with live GLSL editing
- Audio reactive (Web Audio API + FFT)
- Computer vision (MediaPipe/TensorFlow.js)
- Multi-tool compositions
- Design token system (colors, spacing, typography)
- Team workspaces with real-time sync (WebRTC)