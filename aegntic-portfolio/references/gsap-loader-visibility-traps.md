# GSAP + loader visibility traps (aegntic.ai)

Session: 2026-07 quality pass on `feat/anti-dilution-aedex-focus`.

## Failure mode

Preview looked “empty”: mint background, faint logo, maybe MENU ghost. DOM dump still had “I build production AI-agent systems” and aedex copy. User saw spacing/overlap mess and inconsistent chrome; root was often **hidden content**, not missing content.

## Loader

```js
// BAD — hangs if load never completes (CDN GSAP, fonts, huge PNG)
window.addEventListener('load', () => setTimeout(() => loader.classList.add('done'), 600));
```

Prefer delete `#loader`. Minimum if kept:

```js
function dismiss(){ loader?.classList.add('done'); }
document.readyState === 'complete' ? dismiss() : addEventListener('load', () => setTimeout(dismiss, 350));
setTimeout(dismiss, 1200); // hard ceiling
```

## Split text

```js
// BAD — masks words at yPercent 120; if timeline never finishes, H1 gone forever
splitWords(el); // wraps in .split-mask > .split-inner
gsap.fromTo('.hero-headline .split-inner', { yPercent: 120 }, { yPercent: 0, ... });
```

Fix: no `data-split` on hero / section titles. Optional motion only on non-critical chrome.

## gsap-ready hide CSS

```css
/* BAD — hides all reveals as soon as class is set */
body.gsap-ready .reveal-fade { opacity: 0; }
```

```css
/* BETTER — only after animation system actually armed */
body.gsap-ready.gsap-armed .reveal-fade { opacity: 0; }
body.gsap-ready:not(.gsap-armed) .reveal-fade { opacity: 1; }
```

Default: content readable without JS.

## ScrollTrigger reverse

`toggleActions: 'play none none reverse'` + `fromTo(..., { opacity: 0 })` re-hides on scroll up. Prefer `play none none none` or animate only `y` with opacity always 1.

## Work / service clips

Absolute stacked `.service-card` + clip-path scrub = overlapping titles. Prefer simple column stack unless scrub is verified in real browser after load.

## Headless QA notes

- `google-chrome --screenshot` = **viewport**, not full page.
- `#aedex` hash often does not scroll in headless; use CDP `scrollIntoView` or dump-dom text probe.
- First check blank-home: if only splash/empty mint → loader/GSAP, not IA.

## Acceptance (home)

1. Dark MENU pill (`#0c1016` on `#f0f6f8`)
2. Hero H1 fully legible without interaction
3. Robot + watermark don’t obscure H1
4. Scroll shows aedex promo, work, services, CTA without blank sections
