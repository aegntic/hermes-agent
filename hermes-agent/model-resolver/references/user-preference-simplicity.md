# User Execution Preferences for model-resolver

User explicitly corrected over-engineering ("you are complicating things", "just find out the latest SOTA models").

Core rules when using or extending this skill:

- Keep output and logic minimal and direct.
- Do not add unnecessary abstraction layers or complex alias systems unless requested.
- When the user states a goal, execute fully without asking clarifying questions.
- Prioritize surfacing both public SOTA and shadow/experimental models.
- Prefer simple functions (`print_latest_models`, `get_latest_models`) over elaborate resolution logic.

This preference was observed during the May 2026 model intelligence work.