# Skip-Nothing Preference

## Trigger
User explicitly says "skip nothing", "the end got skipped", "complete everything", or flags that a summary response left parts of the task unfinished.

## Required Behavior
- Do not use the standard "→ skipped: X, add when Y" summary format for the deliverables in that session.
- Execute every subtask to completion (no high-level summaries that defer work).
- Report concrete results of the full execution (e.g., "Build succeeded after restoring original template and applying only safe text substitutes").
- In code-first responses, still lead with the runnable command or final artifact, but follow with explicit confirmation that all requested parts were completed.

## Example from Session
User: "most of the task is complete, but the end got skipped. skip nothing."
Context: Agent had used the ponytail skipped format after partial adaptation of a high-fidelity Next.js template (hero-section letter spans, navbar, metadata).
Lesson: When this signal appears, switch to exhaustive mode for that task.

## Related
- Core rule exception in SKILL.md
- Applies on top of ponytail-lite shape
