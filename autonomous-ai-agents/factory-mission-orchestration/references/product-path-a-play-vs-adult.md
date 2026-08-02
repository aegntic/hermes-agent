# Path A (Play) vs adult-admin risk (class notes)

Not legal advice. Operational shipping heuristics from Insidher GTM work.

## Will “adult admin” pass Google Play as-is?

**Usually no / high reject–suspend risk** if listing, copy, or residual strings read as commercial sexual services, escort ops, or “undetectable AI girlfriend/booking agent.”

## Hard gates (any path)

1. **Age verification L2+** (vendor KYC) before send/deposit — checkbox alone is not enough for production claims  
2. **Honest AI disclosure** to the operator; ban “clients never know” marketing on public stores  
3. **Human gate** on deposit confirmation (keep fail-closed)  
4. **SMS permissions** — RECEIVE/SEND/READ are restricted; need default-SMS story, strong declaration, or cloud number (Twilio) pivot  
5. **Payments** via licensed PSP + refund/terms if deposits exist  

## Two durable paths

| Path | Distribution | Adult ops |
|------|--------------|-----------|
| A Professional productivity | Google Play + waitlist | Out of binary + listing |
| B Restricted | Private / enterprise APK | Separate package, tenant, counsel |

**Do not** mix Path B into a Path A Play binary with a hidden flag.

## Canonical long-form

Insidher example: `02_Showcase/THRESHOLD-INC/insidher-v1/docs/GO_TO_MARKET_AND_COMPLIANCE.md`

## Engineering follow-ons when executing Path A

- Professional defaults in onboarding/walkthrough/LLM prompts/confirm SMS  
- `ensureSchema` on Workers **fetch** (not only queue/cron)  
- OpenRouter: smoke **chat completions**, prefer `openrouter/free` under free-tier 429s  
- PollWorker one-shot on app start; deviceId rotation orphans outbound  
