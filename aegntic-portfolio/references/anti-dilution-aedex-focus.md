# Anti-dilution + aedex-first (2026-07 session)

## Branch
- `feat/anti-dilution-aedex-focus` @ repo `aegntic/aegnticdotai`
- Plan doc in-repo: `docs/IA-ANTI-DILUTION-PLAN.md`
- Do not treat main as having this until merged.

## Sources of truth
| File | Role |
|------|------|
| `content/projects.json` | Public work list (keep ≤7; aedex first) |
| `content/blog-public.txt` | Allowlisted note slugs for index/sitemap/llms |
| `scripts/build-site.mjs` | Generates public routes + nav shell |
| `public/_redirects` | Must live under public/ for dist |
| `index.html` | Home only — aedex promo uses `--promo-accent:#1fb6ff` |

## Accents
- aegntic person/site teal: `#00b39f`
- aedex product electric: `#1fb6ff` (also in ae-cli `apps/web` globals)
- Share dark chrome `#0c1016` with products; flip `--accent` only

## Keep projects (default)
aedex, cldcde, clawreform, prologue, cognitive-os, ae-audits (demoted), prompt-fail  
Kill pattern: `url: https://github.com/aegntic` org root without real repo.

## New routes added (2026-07)
| Route | Type | Source |
|-------|------|--------|
| `/privacy/` | Policy | `public/privacy/index.html` (generator shell) |
| `/compound-engineering/` | Methodology | Generator function `buildCompoundEngineering()` |
| `/fpef/` | Framework | Generator function `buildFPEF()` |
| `/ae-cli/` | Tool | Generator function `buildAeCli()` |

## Redirects that matter
```
/research /blog/ 301
/research/ /blog/ 301
/cognitive-os.html /cognitive-os/ 301
/audits.html /audits/ 301
```
Never: `/cognitive-os` ↔ `/cognitive-os.html` pair (CF loop).

## Diagnosis that drove the change
Research index was 100% same posts as blog (generator resort only). Dual nav = pure dilution. Audits was over-weighted vs product focus aedex.