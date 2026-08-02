---
name: cognitive-os-global
description: "Install and wire Cognitive OS (aegntic/cognitive-os) as the default cognitive protocol globally across Claude Code, Hermes, Codex, Gemini, Cursor, and Factory Droid. Use when user says make Cos default, install cognitive-os, wire AGENTS.md globally, or multi-harness Cos setup."
version: "1.0.0"
author: "Session-derived"
tags: ["cognitive-os", "AGENTS.md", "multi-harness", "global-default", "claude-code", "hermes"]
trigger_patterns:
  - "cognitive-os"
  - "Cognitive OS"
  - "AGENTS.md default"
  - "global AGENTS"
  - "make Cos default"
  - "aegntic/cognitive-os"
---

# Cognitive OS — Global Default Wiring

Repo: https://github.com/aegntic/cognitive-os  
Master spec: `AGENTS.md` (~699 lines, 16 sections, v3.0).

## Single source of truth (this machine)

```
SSOT = /home/ae/AE/AGENTS.md
```

Verify against upstream before rewiring:

```bash
curl -fsSL -o /tmp/cos-AGENTS.md \
  "https://raw.githubusercontent.com/aegntic/cognitive-os/main/AGENTS.md"
diff -q /tmp/cos-AGENTS.md /home/ae/AE/AGENTS.md
```

Adapters live beside SSOT under `/home/ae/AE/` (`CLAUDE.md`, `CODEX.md`, `GEMINI.md`, plus project copies).

## How each harness loads Cos

| Harness | Global injection point | Project injection | Notes |
|---------|------------------------|-------------------|-------|
| Claude Code | `~/.claude/CLAUDE.md` (always) | project `CLAUDE.md` / `AGENTS.md` | Keep `~/.claude/AGENTS.md` as **ECC registry** (Cos §0.1). Do not replace it with Cos master. |
| Hermes | `~/.hermes/SOUL.md` (always) + CWD context | CWD first-match: `.hermes.md` → `AGENTS.md` → `CLAUDE.md` → `.cursorrules` | Hermes does **not** load `~/.hermes/AGENTS.md`. Global Cos = SOUL block + optional `~/AGENTS.md` when CWD is home. |
| Codex | `~/.codex/AGENTS.md` | project `AGENTS.md` | Prepend Cos; preserve gstack/local appendix. |
| Gemini | `~/.gemini/GEMINI.md` | project files | Prepend Cos; keep UI/role overlay below. |
| Cursor | `~/.cursorrules` (if used) + project | project `.cursorrules` | Thin compact adapter from upstream. |
| Factory | `~/.factory/AGENTS.md` | project `.factory/AGENTS.md` | Shim pointing at SSOT + local droids/MCPs. |

## Wire Cos as global default (checklist)

1. Confirm SSOT exists and matches upstream (or pull master into SSOT).
2. **Backup** every file you will edit (`*.bak.<timestamp>`).
3. Claude: prepend **Master Directive** block to `~/.claude/CLAUDE.md` pointing at SSOT. Leave ECC `~/.claude/AGENTS.md` alone.
4. Hermes: append short **Cognitive OS (default, global)** section to `~/.hermes/SOUL.md` (path + T0–T4 / verify / no Co-Authored-By / paper-trade minimum). Do not dump full 699 lines into SOUL.
5. Home: `ln -sfn /home/ae/AE/AGENTS.md ~/AGENTS.md` (move any non-Cos home inventory to a `.bak` first).
6. Codex / Gemini / Factory: Cos prefix or shim; never silent-delete prior harness content — appendix it.
7. Project install (optional): copy `AGENTS.md` + harness adapter into project root (Vibe-Trading style: Cos master + thin project `CLAUDE.md`).
8. Verify: `head` each pointer; `diff -q` SSOT vs upstream; new sessions required for Claude/Codex/Gemini/Hermes SOUL.

Full path map and example blocks: `references/wire-matrix.md`.

## Project install (per repo)

```bash
cp /home/ae/AE/AGENTS.md /path/to/project/
# Claude Code project adapter (thin): Master Directive + project bridges only
# Cursor: cp .cursorrules
# Factory: cp -r .factory/ as needed
```

Project adapters should say: full spec = `./AGENTS.md` or absolute SSOT; local file = overrides only.

## Pitfalls

1. **Replacing `~/.claude/AGENTS.md` with Cos** — wrong. That file is ECC (63 agents). Cos master goes in project/SSOT + global `CLAUDE.md` pointer.
2. **Putting Cos only in `~/.hermes/AGENTS.md`** — Hermes never loads it. Use SOUL + CWD `AGENTS.md`.
3. **Pastening full 699-line master into SOUL** — burns identity cache forever. Pointer + minimum directives only.
4. **Overwriting gstack / Gemini role overlays** — prepend Cos; keep prior content as appendix.
5. **Assuming current Hermes TUI session reloads SOUL** — SOUL changes apply on next session/process start.
6. **Conflating Cos with Insidher** — Cos is public multi-harness spec; Insidher is a separate private product.

## Verification (mandatory)

```bash
head -3 /home/ae/AE/AGENTS.md
readlink -f ~/AGENTS.md
rg -n "Cognitive OS|cognitive-os" ~/.claude/CLAUDE.md ~/.hermes/SOUL.md ~/.codex/AGENTS.md ~/.gemini/GEMINI.md ~/.factory/AGENTS.md
diff -q <(curl -fsSL https://raw.githubusercontent.com/aegntic/cognitive-os/main/AGENTS.md) /home/ae/AE/AGENTS.md
```

## Related

- Project example: Vibe-Trading `AGENTS.md` + `CLAUDE.md` (Cos master + trading bridges)
- Protected: do not patch bundled `hermes-agent` for this — keep Cos wiring in this skill

## References

- `references/wire-matrix.md` — exact global paths, example Master Directive / SOUL blocks, backup pattern
