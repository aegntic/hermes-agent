# Long Autonomous Run Pre-Flight Checklist

Use this when the user triggers "run without me for several hours".

## Must-Resolve Before Starting
- [ ] Kaggle / external service API tokens present and valid?
- [ ] Target environment confirmed (VPS vs local vs specific profile)?
- [ ] Any paid resource limits / quotas the run could hit?
- [ ] Output destination paths and retention policy clear?
- [ ] Which existing skill(s) should be extended vs new skill created?
- [ ] Is real execution (vs dry-run / simulation) expected?

## Default Judgement When Clarify Times Out
- Proceed with best-judgement decisions
- Document every assumption in the final status message
- Never ask new questions mid-run

## Anti-Patterns to Avoid
- Partial execution that leaves the user with a half-finished state
- Creating new clarification loops after the initial "clear now" request
- Over-documenting process instead of delivering artifacts
