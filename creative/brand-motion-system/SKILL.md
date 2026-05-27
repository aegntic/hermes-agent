---
name: brand-motion-system
description: Build a complete motion design system from brand aesthetic requirements. Translates abstract words (luxury, playful, brutalist, organic) into concrete CSS/JS motion primitives. Produces a 6-file zero-dependency architecture with data-attribute APIs.
keywords: [motion design system, brand motion, animation system, design tokens, easing, luxury web, scroll reveal, parallax, CSS animations, vanilla JS, zero dependency]
---

# Brand Motion System

Build a complete motion design system from aesthetic requirements alone. No animation library needed. Zero dependencies.

## When to Use

- User describes a vibe: "Swedish luxury," "playful fintech," "brutalist portfolio"
- User wants motion but doesn't know animation terms
- User needs a design system, not just animations
- User explicitly says "no subscriptions," "no dependencies," or "keep it simple"

## The 6-File Architecture

Every brand motion system follows this structure:

```
01-tokens.css      # Colors, typography, spacing, motion variables
02-easing.css      # Named easing curves with physical metaphors
03-motion.css      # CSS keyframe primitives + utility classes
04-engine.js       # Scroll observer, reveal, parallax, text splitting, counters
05-components.css  # Pre-built UI patterns (buttons, cards, nav, hero, marquee)
06-demo.html       # Showcase page proving every feature
```

This structure lets the user adopt incrementally. They can start with just `01-tokens.css` and `03-motion.css`, then add the JS engine later.

## Step 1: Translate Brand Words Into Motion Principles

Ask the user (or infer from context) 3-5 brand adjectives. Then translate each into concrete motion parameters.

| Brand Word | Motion Principle | Duration | Easing | Spring Damping |
|-----------|------------------|----------|--------|----------------|
| Luxury / premium | Heavy, silent, never rushed | 600-1800ms | overdamped, no bounce | 30+ |
| Playful / friendly | Bouncy, elastic, alive | 300-600ms | underdamped, overshoot | 8-12 |
| Brutalist / raw | Snappy, immediate, unpolished | 100-200ms | linear or sharp cubic | n/a |
| Organic / natural | Flowing, irregular, breathing | 800-2000ms | sine, ease-in-out | 15-20 |
| Technical / precise | Mechanical, consistent, timed | 200-400ms | step, expo | n/a |
| Editorial / magazine | Dramatic, spaced, curtain-like | 900-1500ms | long deceleration | 25+ |

Write these into the skill's config object in `04-engine.js` and as CSS custom properties in `01-tokens.css`.

## Step 2: Name Easing Curves With Physical Metaphors

Instead of `ease-out-cubic`, use sensations. Non-technical users and designers understand these immediately.

```css
:root {
  --ease-heavy-door:   cubic-bezier(0.16, 1, 0.3, 1);   /* massive object arriving */
  --ease-curtain:      cubic-bezier(0.22, 1, 0.36, 1);  /* fabric unfolding */
  --ease-glacier:      cubic-bezier(0.4, 0, 0.2, 1);    /* barely perceptible drift */
  --ease-statue:       cubic-bezier(0.25, 0.46, 0.45, 0.94); /* micro-adjustment */
  --ease-arrival:      cubic-bezier(0, 0.55, 0.45, 1);  /* presence entering */
  --ease-departure:    cubic-bezier(0.55, 0, 1, 0.45);  /* presence leaving */
  --ease-porcelain:    cubic-bezier(0.075, 0.82, 0.165, 1); /* fragile, ultra-smooth */
  --ease-marble:       cubic-bezier(0.87, 0, 0.13, 1);  /* cold, precise, mechanical */
}
```

Document each with a one-line sensation description. This becomes the design system's shared language.

## Step 3: Build CSS Keyframe Primitives

Design 8-12 core animations that match the brand principles. For luxury systems, these typically include:

- `fade-up` — standard entrance (40px, slow decel)
- `fade-scale` — delicate appearance (scale 0.96)
- `reveal-clip-up` — editorial curtain unveil
- `blur-in` — soft focus to sharp (atmospheric)
- `line-grow` — dividers expanding from center
- `text-reveal` — split characters rotating into view
- `float` — ambient breathing (for backgrounds)
- `drift` — horizontal scroll (for marquees)
- `shimmer` — light wash (for loading states)
- `grain` — animated noise (prevents banding on dark surfaces)

Always include `prefers-reduced-motion` at the top of the file.

## Step 4: Build the JS Engine

A single vanilla JS file (no build step, no dependencies) that provides:

### Scroll Observer
```js
// Auto-reveals elements when they enter viewport
SwedishLuxuryMotion.scrollObserver.init('[data-sl-reveal]');
```

### Reveal API
```js
SwedishLuxuryMotion.animate.reveal(el, {
  type: 'fade-up',      // matches a CSS keyframe
  delay: 0,
  duration: 600,
  easing: 'cubic-bezier(0.16, 1, 0.3, 1)'
});
```

### Stagger Reveal
```js
SwedishLuxuryMotion.animate.staggerReveal('.card', {
  stagger: 80,
  type: 'fade-scale'
});
```

### Text Split + Reveal
```js
SwedishLuxuryMotion.animate.textReveal(el, {
  mode: 'words',        // or 'chars'
  stagger: 150
});
```

### Parallax
```js
SwedishLuxuryMotion.animate.parallax('[data-sl-parallax]', {
  speed: 0.3
});
```

### Magnetic Buttons
```js
SwedishLuxuryMotion.animate.magnetic('.btn-magnetic', {
  strength: 0.3,
  radius: 100
});
```

### Counter Animation
```js
SwedishLuxuryMotion.animate.counter(el, {
  target: 47,
  duration: 1500,
  prefix: '',
  suffix: ''
});
```

### Smooth Scroll
```js
SwedishLuxuryMotion.animate.smoothScroll('#section', {
  offset: 0,
  duration: 900
});
```

### CSS Spring Generator
```js
// Generates a linear() easing string from spring physics
// This replicates the Motion+ /css-spring skill
SwedishLuxuryMotion.utils.generateSpringEasing({
  stiffness: 30,
  damping: 30,
  mass: 2,
  samples: 50
});
// → "linear(0.0000 0.00%, 0.0234 2.00%, ...)"
```

### Page Transitions
```js
SwedishLuxuryMotion.pageTransition.init();
SwedishLuxuryMotion.pageTransition.leave();  // before navigation
SwedishLuxuryMotion.pageTransition.enter();  // after new page loads
```

### Auto-Init
```js
SwedishLuxuryMotion.init();  // wires up scroll reveals, parallax, magnetic buttons, smooth scroll
```

## Step 5: Component Patterns

Build 8-12 component patterns in `05-components.css` that demonstrate the motion system in real UI:

| Component | Motion Features |
|-----------|-----------------|
| `.sl-btn` | Fill-scale hover, underline ghost variant |
| `.sl-link` | Center-growing underline |
| `.sl-card` | Image scale on hover, content lift |
| `.sl-nav` | Mix-blend-mode difference, staggered link reveal |
| `.sl-hero` | Massive type, slow fade-up |
| `.sl-image-reveal` | Mask slide + image scale settle |
| `.sl-marquee` | Infinite drift, opacity hover |
| `.sl-divider` | Scale-from-origin growth |
| `.sl-cursor` | Custom cursor with expansion over interactive elements |
| `.sl-loading` | Shimmer wash, not a spinner |
| `.sl-modal` | Scale + opacity enter, backdrop blur |
| `.sl-text-highlight` | Scroll-linked character illumination |

## Step 6: The Demo Page

`06-demo.html` must be a complete, self-contained landing page that exercises every component and animation. Use real Unsplash images with descriptive alt text. The page should feel like a real brand site, not a documentation page.

Include:
- Fixed nav with mix-blend-mode
- Full-viewport hero with massive type
- Image reveal section with copy
- Product card grid with hover states
- Marquee strip
- Parallax material section with counters
- Button/link interaction showcase
- Footer

## Data-Attribute API Reference

The user adds these to HTML elements. No JS knowledge required.

| Attribute | Effect | Example |
|-----------|--------|---------|
| `data-sl-reveal="fade-up"` | Animate on scroll enter | `<h1 data-sl-reveal="fade-up">` |
| `data-sl-reveal="blur-in"` | Soft focus to sharp | `<img data-sl-reveal="blur-in">` |
| `data-sl-reveal="reveal-up"` | Clip-path curtain unveil | `<div data-sl-reveal="reveal-up">` |
| `data-sl-delay="300"` | Delay in ms | `<p data-sl-delay="300">` |
| `data-sl-duration="slow"` | Token name or ms | `<div data-sl-duration="slow">` |
| `data-sl-parallax="0.3"` | Scroll-linked depth | `<img data-sl-parallax="0.3">` |
| `data-sl-magnetic` | Cursor-following button | `<button data-sl-magnetic>` |
| `data-sl-counter="47"` | Animate number to target | `<span data-sl-counter="47">0</span>` |
| `.sl-stagger` | Parent class for staggered children | `<div class="sl-stagger">` |
| `.sl-stagger-tight` | Tight stagger variant | `<ul class="sl-stagger-tight">` |
| `.sl-stagger-relaxed` | Relaxed stagger variant | `<ul class="sl-stagger-relaxed">` |

## Adapting to Different Brands

To reuse this skill for a different aesthetic:

1. **Change the brand words** in Step 1 — extract new adjectives from the user's request
2. **Update the color tokens** in `01-tokens.css` — map brand palette to the semantic slots (bg, surface, text, accent, border)
3. **Update the motion tokens** — adjust durations, easing curves, and spring constants to match the new brand feel
4. **Keep the file structure** — the 6-file architecture is brand-agnostic
5. **Rename the prefix** — change `sl-` to a brand-specific prefix (e.g., `byr-` for Byredo, `acn-` for Acne)
6. **Update the demo content** — rewrite copy and images to match the new brand world

## Integration With Animation Libraries

This system is intentionally library-free, but it composes well with others:

- **Anime.js v4**: Use for complex timelines and SVG morphing. Keep this system's tokens and easing.
- **GSAP + Lenis**: Use for ScrollTrigger pinning and advanced scroll effects. Keep this system's reveal API for simple cases.
- **React/Vue**: Wrap the data-attribute API in components. The CSS and JS engine work unchanged.

## Gotchas

1. **Custom cursor hides system cursor** — use `@media (pointer: fine)` so touch devices keep default behavior
2. **Parallax + scroll observers can conflict** — throttle parallax updates to 16ms, keep observers passive
3. **Clip-path reveals need overflow:hidden** — always set on the parent container
4. **Stagger timing with many children** — cap stagger delay so the last item doesn't wait forever. Use `Math.min(index * stagger, maxDelay)`
5. **Image reveals need aspect-ratio or fixed height** — the mask animation depends on known dimensions
6. **Mix-blend-mode difference on nav** — only works if the nav text is light and the background varies. Test on both light and dark sections
7. **Spring linear() curves** — `generateSpringEasing()` approximates a spring. For true spring physics, use WAAPI with spring timing functions (limited browser support) or Anime.js `createSpring()`
8. **Counter animation with decimals** — `toFixed()` can produce `-0.00`. Clamp near-zero values to 0 before formatting
9. **IntersectionObserver thresholds** — `0.15` works for most reveals. Use `0.3` for image reveals so more of the image is visible before animating
10. **Font loading** — custom fonts must load before text-splitting runs, or measurements will be wrong. Use `document.fonts.ready` before initializing text reveals

## Example: Minimal Integration

```html
<!DOCTYPE html>
<html>
<head>
  <link rel="stylesheet" href="01-tokens.css">
  <link rel="stylesheet" href="03-motion.css">
</head>
<body>
  <h1 data-sl-reveal="fade-up">Hello</h1>
  <p data-sl-reveal="fade-up" data-sl-delay="200">World</p>

  <script src="04-engine.js"></script>
  <script>SwedishLuxuryMotion.init();</script>
</body>
</html>
```

## Reference Implementation

A complete Swedish luxury motion system was built and pushed to GitHub:
https://github.com/aegntic/sota-suite

Study its file structure, naming conventions, and component patterns as the canonical example of this skill in action.
