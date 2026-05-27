---
name: autonomous-execution
description: Rules for long-running, zero-interruption autonomous sessions. Triggered when user says variations of "run without me for hours", "complete the full task now", "no more questions", or explicitly wants video/output files instead of scaffolding.
version: 0.1.0
---

# Autonomous Execution Protocol

## Core Rule
Never state "executing now", "working on it", or "this will run" without an immediate, visible tool call that produces observable progress or output in the same turn.

## When User Requests Long Autonomous Runs
- Only emit statements that are immediately followed by tool calls.
- Prefer real file output, video generation, or concrete results over plans, command lists, or "ready to" scaffolding.
- If the task cannot produce the desired artifact (e.g. video) in the current step, state the exact blocker and the smallest next concrete action — do not promise future phases.

## Communication Style
- Short status only after tool results.
- No filler phrases that sound like progress without action.
- When user corrects approach mid-session, embed the correction into this skill immediately.

## Pitfalls to Avoid
- Vague forward-looking statements ("I am building X that will produce Y").
- Treating command emission or dataset prep as the end goal when user has asked for final artifacts (video, rendered output, etc.).
- Over-promising autonomous completion when the actual generation step requires interactive notebooks or external quotas.

## Related Skills
- autonomous-youtube-documentary-pipeline (primary consumer of this behavior)
