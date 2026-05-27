---
name: youtube-channel-naming
description: Systematic viability research for YouTube channel names — checks existing channels, trademarks, domains, social presence, and platform policy risks.
triggers:
  - "channel name idea"
  - "is this name available"
  - "check if this channel name is taken"
  - "name my YouTube channel"
  - "brand name availability"
  - "trademark check"
  - "rename my channel"
related_skills:
  - yt-empire-researcher
  - sleepmoney-production-pipeline
---

# YouTube Channel Naming — Viability Research

## Purpose
Before committing to a channel name, run a systematic conflict check across trademarks, existing channels, domains, and platform policy landmines. Prevents rebrand pain and legal exposure.

## Trigger Conditions
Activate when the user proposes a channel name, asks for availability checks, or wants naming ideas for a new channel.

---

## Phase 1: Conflict Sweep

Run these searches in parallel for the EXACT name and common variants (no spaces, hyphens, alternate spellings):

### 1.1 YouTube Channel Existence
```
"[name]" OR "[namevariant]" site:youtube.com/channel
"[name]" OR "[namevariant]" YouTube channel
```

### 1.2 Trademark Registration
```
"[name]" trademark registered
"[name]" trademarkia justia
"[name]" entertainment services trademark
```

### 1.3 Domain / Web Presence
```
[name].com OR [namevariant].com
"[name]" podcast OR "[name]" blog
```

### 1.4 Social Media Handles

Check ALL of these. Never skip Telegram:
```
@[name] Instagram OR TikTok OR Twitter
@[name] Telegram (t.me/[name])
"[name]" LinkedIn company
```

---

## Phase 2: Risk Assessment

Score each finding:

| Finding | Severity | Action |
|---------|----------|--------|
| Registered trademark in entertainment/education | RED — Dead on arrival | Kill it immediately |
| Active YouTube channel with 1K+ subs / 100+ videos | RED — Search collision | Kill or pivot |
| Active podcast with audience + website | YELLOW — Brand confusion | Strongly avoid |
| Empty/placeholder YouTube channel | YELLOW — Handle squatting | Risky, may conflict later |
| Domain taken + active site | YELLOW — SEO competition | Factor in, not fatal |
| Only social mentions, no branded channel | GREEN — Proceed with check | Safe to claim |
| Zero hits anywhere | GREEN — Unclaimed | Best case |

---

## Phase 3: Platform Policy Check

YouTube's classifier is literal. It does not understand irony, wordplay, or absurdist humor.

### Auto-kill keywords in channel names:
- Sexual violence terms ("rapist," "molester," etc.) → instant demonetization/suppression
- Sexually suggestive terms ("thot," "ho," "slut," "onlyfans" adjacent) → adult-content classification, demonetization, age-restriction, discovery throttling
- Racial slurs or hate symbols → termination risk
- Drug paraphernalia references → age-restriction / limited ads
- Weapons + violence combos → algorithmic throttling
- Medical misinformation framing → strikes

### Edgy-but-safe alternatives:
- Replace literal profanity/violence with metaphor or phonetic twist
- Test the name in YouTube's own search bar — if it auto-suggests nothing or flags "restricted," it's risky
- When in doubt, err toward the name that survives mass-reporting from opposing channels

---

## Phase 4: Concept Alignment + Genre Collision

Even if clean, does the name signal the right niche?

- Search results for the name should not overwhelmingly point to a different industry (e.g., "Harmonic History" returns music theory and guitar transformers)
- The name should be spellable from speech and searchable from memory
- Avoid names that require explanation to understand the pun — discovery happens in search, not in conversation

### Genre Collision Risk

A name can be trademark-clean and socially unclaimed, yet already occupied by a different content genre. This creates search-intent confusion and SEO competition.

| Collision Type | Example | Risk |
|----------------|---------|------|
| Food/review genre | "slopreview" = food review genre on TikTok/YouTube | HIGH — misleads algorithm and viewers |
| Gaming term | "glitch" + common game title | MEDIUM — search pollution |
| Music/artist name | Single word that matches a band or song | MEDIUM — copyright strikes, search collision |
| Existing meme/hashtag | "slop" already has AI-content meme baggage | LOW-MEDIUM — context dependent |

**Check:** Search the exact name on TikTok and YouTube *without* your niche keywords. If unrelated videos dominate, the name has genre collision.

---

## Phase 5: Alternative Generation

If the name is taken or risky, generate 5–10 alternatives in the same conceptual space using these prompt patterns:

| Technique | Example |
|-----------|---------|
| Swap synonym | History → Chronicle, Annal, Chronicle |
| Add modifier | [Name] → [Name]: Unauthorized, The [Name], [Name] Report |
| Neologism | Predict → Postdict, Foresight → Hindsight → Retrocausal |
| Poetic reframe | Stolen Story → Narrative Hostage, Hijacked History |
| Temporal framing | Slop → Afterslop, History → Post-History, Truth → Post-Truth |
| Absurdist but safe | His Story The Rapist → His Story, Not Ours / The Story Hijackers |

### Rebrand suffixes (when base name is locked everywhere)
If the exact name is taken on all platforms, test these suffixes immediately before pivoting conceptually:

| Suffix | Vibe shift | Example |
|--------|------------|---------|
| **world** | Expansive, universe-building | wwwrong → wwwrongworld |
| **verse** | Meta, self-referential | wwwrong → wwwrongverse |
| **lab** | Experimental, clinical | wwwrong → wwwronglab |
| **dump** | Raw, unfiltered, chaotic | wwwrong → wwwrongdump |
| **feed** | Stream-of-consciousness | wwwrong → wwwrongfeed |
| **cast** | Podcast/video hybrid | wwwrong → wwwrongcast |
| **tv** | Media channel signal | wwwrong → wwwrongtv |
| **hq** | Central command | wwwrong → wwwronghq |
| **official** | Generic fallback, dilutes brand | use only as last resort |

Also test phonetic variants: `0` for `o`, `q` for `g`, `x` for `cks`, dropping vowels.

Run each alternative through Phase 1 before presenting.

---

## Output Format

Return a concise verdict table:

| Name | Trademark | YouTube | Web/Social | Policy Risk | Verdict |
|------|-----------|---------|------------|-------------|---------|
| Future Hindsight | Registered (#5932055) | Active 1.18K subs | futurehindsight.com | Low | RED — Dead |
| Harmonic History | None found | 2 channels exist | None | Low | YELLOW — Collision |
| Historical Therapist | None found | None | None | Low | GREEN — Clean |

Then provide:
1. One-paragraph verdict on each name
2. If RED/YELLOW: 5–10 vetted alternatives in the same conceptual space
3. Recommended pick with rationale

---

## Phase 6: Lock the Identity (Post-Selection)

Once a name is chosen, the user must claim handles and domains immediately. Provide direct hyperlinks in this exact format so they can open tabs themselves:

```
https://www.youtube.com/@[name]
https://www.instagram.com/[name]
https://www.tiktok.com/@[name]
https://x.com/[name]
https://t.me/[name]
```

Also link domain registrars with the name pre-filled:
```
https://www.namecheap.com/domains/registration/results/?domain=[name].com
https://porkbun.com/checkout/search?q=[name].com
```

If browser automation is unavailable, do NOT attempt to fix infrastructure-level backend failures (Camofox/Playwright bridge servers). Instead, fall back immediately to providing direct clickable hyperlinks and instruct the user to check availability themselves by looking for "page not found" or "user doesn't exist" messages.

---

## Phase 7: Parallel Brand Asset Creation (Optional)

Once the name is locked, spawn 2–4 parallel subagents to build the brand package simultaneously:

| Subagent | Output |
|----------|--------|
| Brand identity | `brand.md` — persona, voice, colors, typography, logo concept |
| Web copy | `landing-page.md` — hero, about, CTAs, SEO meta |
| Trailer + watermark | `trailer-script.md` + `watermark.md` — 90-sec script, sigil specs |
| Content + pipeline | `content-calendar.md` + `production-pipeline.md` — pillars, episode formats, workflow |

Target directory: `[workspace]/[channel-name]/`

---

## Pitfalls Learned

1. **"No trademark found" is not "no trademark exists."** USPTO databases lag; also check Trademarkia and Justia.
2. **YouTube channels with 1 video from 3 years ago are still squatters.** The algorithm may already associate that name with dead content.
3. **Wordplay with sexual violence terms is platform suicide.** YouTube's classifier kills channels before a human ever reviews them.
4. **A name can be legally unclaimed but conceptually occupied.** If 3 Instagram accounts and a Substack already own the mental space, you're fighting uphill.
5. **A name can be trademark-clean but suffer genre collision.** "Slopreview" is unclaimed as a brand but already means food-review content on TikTok.
6. **Always check the variant without spaces.** `futurehindsight` and `future-hindsight` are different search universes; claim both.
7. **Subculture/conspiracy theory baggage travels with keywords.** Names like "Tartarian," "mud flood," or "ancient aliens" carry pre-existing lore expectations. If your content plan does not include that specific theory, the name will mislead viewers and box you in. Check Reddit, alternative-history forums, and mainstream coverage (Bloomberg, academic papers) for how the term is already used.
8. **Clinical-professional titles create safe-but-edgy personas.** "Therapist," "analyst," "coroner," or "archivist" as host framing lets you handle dark/conspiratorial material with a calm, analytical voice. Platform-safe, algorithm-friendly, and distinct from the shouty-conspiracy-channel trope.
9. **Preserve conceptual DNA when killing an edgy name.** If policy forces you to drop a wordplay name (e.g., "His Story The Rapist"), identify the *core idea* (narrative hijacking, stolen history, hidden forces) and translate it into platform-safe language ("Tartarian Therapist," "The Story Hijackers," "Narrative Parasites") rather than starting from scratch.
10. **Browser automation fails silently.** The `browser_navigate` tool depends on an external bridge server (Camofox/Playwright) that can die without warning. Do not waste turns trying to restart it. Fallback to direct hyperlinks immediately.
11. **Search results are not ground truth for availability.** When a user reports a name is taken on all platforms, believe them unconditionally. Search engines miss recent claims, private accounts, region-locked profiles, and handles reserved during signup flows. Never argue with the user's lived verification. Pivot immediately.
12. **YouTube handle availability: the `web_extract` 404 test is the most reliable automated check.** `web_extract` on `https://www.youtube.com/@[name]` returning a 404 page with "This page isn't available" is definitive proof the handle is free. Use this as the primary check. If it returns any other page (channel page, 403, redirect), the handle is occupied.
13. **Instagram / TikTok / X block scrapers entirely.** `web_extract` and `web_search` site-specific queries both fail or return incomplete results. The only reliable signals are: (a) `web_search` for the exact handle string across the web, (b) direct user verification by visiting the profile URL, (c) checking the platform's own search bar. Present handles as "likely available" rather than "confirmed clean" when scrapers are blocked.
14. **Never dismiss Telegram.** Users building cross-platform empires expect Telegram as a standard handle alongside YouTube, Instagram, TikTok, and X. Always include `t.me/[name]` in availability checks, handle-claiming links, and brand-securing instructions.
15. **Decision fatigue is real. After 10+ name iterations, stop.** If you've found a name that's legally clean, conceptually aligned, and available on the platforms that matter, commit. The marginal gain from a "perfect" name is less than the cost of a squatter taking your second-best option while you deliberate. Lock the identity and start building.

14. **Instagram / TikTok / X block scrapers entirely.** `web_extract` and `web_search` site-specific queries both fail or return incomplete results. The only reliable signals are: (a) `web_search` for the exact handle string across the web, (b) direct user verification by visiting the profile URL, (c) checking the platform's own search bar. Present handles as "likely available" rather than "confirmed clean" when scrapers are blocked.

15. **The user will check availability themselves if you give them direct hyperlinks.** Do not stall trying to fix broken infrastructure. When `browser_navigate` fails, immediately provide clickable URLs in the exact format `https://platform.com/@[name]` so the user can open tabs and verify in seconds. Speed matters more than automation.

16. **Never dismiss Telegram.** Users building cross-platform empires expect Telegram as a standard handle alongside YouTube, Instagram, TikTok, and X. Always include `t.me/[name]` in availability checks, handle-claiming links, and brand-securing instructions.