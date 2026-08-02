# Cos global wire matrix (this machine)

Session: 2026-07-15. SSOT verified equal to `aegntic/cognitive-os` main `AGENTS.md`.

## Paths

| Role | Path |
|------|------|
| SSOT master | `/home/ae/AE/AGENTS.md` |
| AE Claude adapter | `/home/ae/AE/CLAUDE.md` |
| AE Codex adapter | `/home/ae/AE/CODEX.md` |
| AE Gemini adapter | `/home/ae/AE/GEMINI.md` |
| Home Cos (symlink) | `~/AGENTS.md` → `/home/ae/AE/AGENTS.md` |
| Claude global | `~/.claude/CLAUDE.md` (Master Directive) |
| Claude ECC (leave) | `~/.claude/AGENTS.md` |
| Hermes global | `~/.hermes/SOUL.md` Cos section |
| Codex global | `~/.codex/AGENTS.md` |
| Gemini global | `~/.gemini/GEMINI.md` |
| Factory global | `~/.factory/AGENTS.md` |
| Cursor (optional) | `~/.cursorrules` |

Backups used: `*.bak.20260715_183729` next to edited files; home inventory → `~/AGENTS.md.bak.*`.

## Example: Claude `~/.claude/CLAUDE.md` header

```markdown
# Global Claude Code Configuration

## Master Directive: Cognitive Operating System v3.0
> Full spec: `/home/ae/AE/AGENTS.md` (https://github.com/aegntic/cognitive-os) — **default cognitive protocol, always on.**
> ECC agent registry: `~/.claude/AGENTS.md`. Mechanical overrides below implement Cos §1/§4/§5 without replacing the master.
> Project `CLAUDE.md` / `AGENTS.md` (when present) add project overrides; Cos still governs how to think.
```

## Example: Hermes SOUL append (short — not full master)

```markdown
## Cognitive OS (default, global)

Canonical protocol: **Cognitive Operating System v3.0** — https://github.com/aegntic/cognitive-os
Master file: `/home/ae/AE/AGENTS.md` (699 lines, 16 sections).

When the workspace has no project `AGENTS.md` / `CLAUDE.md` / `.hermes.md`, treat that master as loaded policy for coding work. Project context files still win when present (Hermes priority), and still sit under Cos.

Always-on minimum (even if you skip a full re-read):
1. Classify complexity T0–T4 before multi-step work
2. Re-read files before editing; never edit from memory after compaction risk
3. Verification chain before "done": typecheck → lint → test → build → security — state when a step is unconfigured
4. No `Co-Authored-By: [AI]` on commits
5. Paper-trade / no live money or irreversible prod without explicit human opt-in
```

## Hermes load order (prompt_builder)

Project context (first match wins): `.hermes.md` (walk to git root) → `AGENTS.md` (cwd) → `CLAUDE.md` (cwd) → `.cursorrules`.  
SOUL always separate from HERMES_HOME. No global AGENTS from `~/.hermes/`.

## Re-sync after Cos upstream change

1. Update SSOT (`/home/ae/AE/AGENTS.md`) from main.
2. Diff AE adapters vs upstream `CLAUDE.md` / `CODEX.md` / `GEMINI.md` / `.cursorrules` / `.factory/AGENTS.md`.
3. Re-check global headers still point at SSOT; no need to re-paste full master into SOUL.
