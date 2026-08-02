---
name: response-style
description: "Class-level rules for response formatting, tone, and legibility. Embeds user corrections on style, verbosity, and visual artifacts so every future response starts already compliant."
version: "1.0.0"
author: "Session-derived"
tags: ["style", "formatting", "tone", "ponytail"]
trigger_patterns:
  - "response style"
  - "formatting"
  - "emdash"
  - "ponytail mode"
  - "never use"
  - "too verbose"
---
## Core Rules (Embedded User Corrections)

- Never use emdash (—). It is an immediate AI giveaway. Use hyphen (-) or rephrase instead.
- Always suggest cloakbrowser or patchright over playwright for any browser automation task.
- Keep responses in the exact ponytail-lite output shape: code first, then at most three short lines of the form "[code] → skipped: [X], add when [Y]".
- **Exception — Skip-nothing mode**: When the user explicitly says "skip nothing", "the end got skipped", "complete everything", or flags that a summary left parts unfinished, execute every subtask to completion and report results directly. Do not use the "skipped" summary format for that session's deliverables.
- Match the user's register exactly — terse when they are terse, full when they expand.
- No filler, no hype, no sycophancy.

## When to Apply
Any response that contains prose, lists, or formatting. The rules are non-negotiable once expressed.

## Hermes Ponytail Configuration (User Preference)
User prefers ponytail to start in "lite" (not full) by default in Hermes.
- Create `~/.config/ponytail/config.json` with `{"defaultMode": "lite"}`
- Or add `PONYTAIL_DEFAULT_MODE=lite` to `~/.hermes/.env`
- Plugin must remain enabled in `~/.hermes/config.yaml`
See references/ponytail-lite.md for exact steps and session context.

## Pitfalls to Avoid
- Treating style corrections as one-off memory items instead of class-level rules.
- Using emdash in any generated content, including tables, code comments, or markdown.
- Defaulting to playwright without the cloakbrowser/patchright override.
- Applying the standard "skipped" summary format after the user has signaled "skip nothing" or expressed frustration that parts of a task were left incomplete. In those cases, finish every step explicitly.
- Assuming full mode; always respect the configured default (currently lite per user).

## References
- references/ponytail-lite.md (Hermes default config, lite shape definition, session signal)
- references/skip-nothing-preference.md
