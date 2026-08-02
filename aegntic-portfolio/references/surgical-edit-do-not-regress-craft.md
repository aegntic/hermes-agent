# Surgical edits — do not regress working craft

## Trigger

User says fixed parts are good but **unbroken parts got worse** after a “quality” or GSAP/layout pass.

## Root failure mode

Agent treats “layout QA” as license to rewrite homepage motion, spacing, and section models. Result: dual-chrome fixed on subpages, but home services stack, intro bleed, split animations, and loader feel broken or flattened.

## Correct sequence

1. Identify the **reported** surface (CTA arm, subpage menu, etc.).
2. If home craft was good on `main` / last approved commit:  
   `git checkout <good> -- index.html` (or cherry-pick CSS blocks only).
3. Re-apply intentional deltas only:
   - Menu IA (Work / Notes / aedex / Cognitive OS / About)
   - aedex promo + electric override
   - Cognitive OS home section
   - Work keepers + allowlist (content files, not home CSS)
   - Loader hard-ceiling (≤2s) without deleting the loader pattern if main had it
4. Build + shot the **changed** sections. Do not “improve” unmentioned sections.

## Forbidden “helpful” changes without a named bug

- Killing all `data-split` / ScrollTrigger because headless showed blank once
- Forcing services from absolute/sticky stack → plain flex “because QA said so”
- Linking `site.css` into home when home already has a complete token system
- Renaming every heading for “dedupe” when brand voice wanted “Selected work.”
- Shrinking hero/intro spacing globally to chase one empty band

## Allowed root-cause fixes (when that IS the bug)

- Loader never dismisses → ceiling timer
- Split leaves H1 at yPercent 120 with no complete → fix that timeline or remove split on **that** node only
- Subpage mobile nav dead → shell emits home `.nav-menu-btn`, not home rewrite

## Checklist before commit

- [ ] Diff of `index.html` is mostly content/IA, not 300-line CSS/JS churn
- [ ] Services / intro / hero motion still match the restored baseline unless listed in commit message
- [ ] Cos page and home Cos section still linked
- [ ] Branch only until approve
