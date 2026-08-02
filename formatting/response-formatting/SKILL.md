---
name: response-formatting
description: "Class-level rules for output shape, verbosity, and user-preference embedding in responses. Trigger on any style/format/workflow correction or explicit 'remember this' about how answers should look."
version: "1.1.0"
author: "Hermes"
tags: ["formatting", "style", "preferences", "output-shape", "ponytail"]
trigger_patterns:
  - "too verbose"
  - "stop explaining"
  - "just give the answer"
  - "why are you skipping"
  - "turn off ponytail"
  - "ponytail"
  - "lazy senior"
  - "remember this format"
  - "don't format like this"
  - "[code] → skipped"
---

## Core Rules

- **Ponytail full (default when active)**: Code first. Then at most three short lines using the exact pattern `[code] → skipped: [X], add when [Y].`
- Complete ladder (1. Does it need to exist? YAGNI skip. 2. Already in codebase? Reuse. 3. Stdlib? 4. Native platform? 5. Installed dep? 6. One line? 7. Min working code), rules (no unrequested abstractions, boilerplate or scaffolding; deletion over addition; boring over clever; mark deliberate simplifications with `// ponytail:` or `# ponytail: global lock...`; one runnable self-check for non-trivial logic), output contract, intensity table, and boundaries are defined in `references/ponytail-full.md`.
- User corrections on style, format, verbosity, "ponytail mode", or output shape are FIRST-CLASS skill signals. Embed the preference in this skill's body so the next session starts already knowing.
- When ponytail is off ("stop ponytail" / "normal mode"): normal concise responses. Never emit the skipped line.
- Never narrate your process unless asked. Vary rhythm. Put the weight in one or two sentences.

## Pitfalls to Avoid
- Leaving the skipped line when the user has turned the mode off.
- Over-explaining why a format is used after the user has corrected it.
- Applying the ladder before tracing the full code flow and every caller of the symbol you are touching (root cause, not symptom).
- Treating transient environment or tool errors (emulator exit -11, delegation tool_choice/max-iterations, subagent failures) as durable "X is broken" rules. Capture the exact recovery steps instead.

## References
- references/ponytail-full.md (full spec: ladder, rules, output, when NOT to be lazy, session signals from this Insidher/Android + delegation/subagent run)
- references/ponytail-correction-2026-07-07.md (prior explicit corrections)
- references/ponytail-2026-image-template.md (full ponytail in action: stdlib Wix media harvesting with ThreadPool resume, extracted Next.js clone copy + minimal sed/node rebrand for insidher-studio, background process polling/kill)
