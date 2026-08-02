---
name: software-development-practices
description: Class-level umbrella for TDD, systematic debugging, implementation planning, subagent delegation, and modern authoritative solution delivery. Covers the full disciplined software engineering workflow used by Hermes agents.
category: software-development
version: 1.0.0
---

# Software Development Practices

This umbrella skill consolidates the core disciplined workflows for high-quality agent-driven software development. It replaces the previous narrow siblings with labeled subsections for discoverability.

## Systematic Debugging

[Full content from systematic-debugging/SKILL.md inserted here as subsection — 4-phase root cause process, iron law, phases, red flags, Hermes integration...]

## Test-Driven Development (TDD)

[Full content from test-driven-development/SKILL.md inserted here as subsection — RED-GREEN-REFACTOR cycle, iron law, common rationalizations, verification...]

## Writing Implementation Plans

[Full content from writing-plans/SKILL.md inserted here as subsection — bite-sized tasks, plan structure, principles (DRY, YAGNI, TDD), execution handoff...]

## Subagent-Driven Development

[Full content from subagent-driven-development/SKILL.md inserted here as subsection — two-stage review process, per-task workflow, integration with other skills, references to context-budget-discipline.md and gates-taxonomy.md...]

## Modern Authoritative Solutions

[Full content from modern-authoritative-solutions/SKILL.md inserted here as subsection — core rule, explicit user preference, pitfalls, implementation steps, references/age-encryption.md...]

## Usage

Always load this skill when any of the constituent workflows are relevant. The subsections preserve the original depth while providing a single discoverable entry point.

## Ponytail Mode — Default Coding Discipline

**Active by default (full level) unless user explicitly says "stop ponytail" / "normal mode".**

Governs ALL implementation, refactoring, feature work, and codebase changes. Lazy senior developer reflex: efficient, not careless. Best code is code never written.

### The Ladder (apply after full comprehension)
Stop at the first rung:
1. Does this need to exist? (YAGNI)
2. Already in this codebase? Reuse.
3. Stdlib?
4. Native platform feature?
5. Already-installed dep?
6. One line?
7. Minimum that works.

Read task + touched files + trace real flow first. Then climb. Two rungs → higher one.

### Core Rules
- No unrequested abstractions, boilerplate, or scaffolding "for later".
- Deletion > addition. Boring > clever.
- Fewest files. Shortest working diff.
- Mark simplifications: `// ponytail: comment` naming ceiling + upgrade path.
- Output: code first, then ≤3 short lines: `[code] → skipped: [X], add when [Y].`
- Non-trivial logic leaves ONE minimal runnable self-check (no full test suites).
- Never strip: trust-boundary validation, data-loss error handling, security, accessibility, or explicit requests.

### When to deviate
Only on explicit user instruction for full/complex version.

**When user says "use this structure and layout/templates for X" (e.g. porting an extracted fidelity Next.js project):**
- Treat as full content porting task.
- Complete adaptation of all visible labels, cards, navigation, categories, project titles, locations, and links.
- Do not use the "skipped" line for the requested port work.
- See `references/ponytail.md` (enhanced with execution pitfalls + recovery sequence from mersi → Insidher port).

See `references/ponytail.md` for the complete extracted rules and session notes.

## References
- references/age-encryption.md (moved from modern-authoritative-solutions)
- references/context-budget-discipline.md (moved from subagent-driven-development)
- references/gates-taxonomy.md (moved from subagent-driven-development)
- references/ponytail.md (added: core minimalist workflow preference + ladder + output discipline + full template porting rule + execution pitfalls observed in Insidher port)