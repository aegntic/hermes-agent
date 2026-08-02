---
name: claude-sota-suite
description: State-of-the-Art template system — generate high-performance web templates with real Core Web Vitals optimization, AI-enhanced generation, and professional design principles.
---

# SOTA Template Suite — Performance Optimization Engine

State-of-the-Art Template System delivering measurable performance improvements through real Core Web Vitals optimization and solid design principles.

## When to Use
- Generating high-performance landing pages, web apps, or dashboards
- Optimizing existing sites for Core Web Vitals
- Creating professional portfolios or e-commerce platforms
- Building SaaS platforms with multi-tenant architecture
- Needing measurable performance improvements

## Template Categories

| Type | Key Features |
|------|-------------|
| Landing Pages | High-conversion, mobile-first, performance-optimized |
| Web Applications | PWA features, advanced animations, WebAssembly |
| E-commerce | Enterprise shopping, payment integration, optimized checkout |
| Portfolios | Solid design, scroll animations, case study showcases |
| Dashboards | Real-time data visualization, analytics integration |
| Blog Systems | SEO-optimized, advanced typography, engagement analytics |
| SaaS Platforms | Multi-tenant auth, billing, subscription management |

## Performance Benchmarks

All generated templates must meet:
- **LCP**: < 2.5s (aggressive) / < 4.0s (balanced)
- **CLS**: < 0.1 (all targets)
- **INP**: < 200ms (aggressive) / < 300ms (balanced)
- **FCP**: < 1.8s (aggressive) / < 3.0s (balanced)
- **Bundle Size**: < 250KB gzipped (landing pages)
- **Animation Performance**: 60fps minimum

## Generation Workflow

### Step 1: Gather Requirements
Ask the user for:
- Template type (landing page, web app, etc.)
- Performance target (aggressive / balanced)
- Component framework (React, Vue, HTML, Svelte)
- Design system preferences

### Step 2: Generate Template
Use `write` to create the template with:
- Semantic HTML5 structure
- CSS custom properties for theming
- GPU-accelerated animations (transform, opacity only)
- Lazy loading for images and below-fold content
- Proper font loading (font-display: swap)
- Responsive design with mobile-first approach

### Step 3: Optimize Performance
Apply optimizations:
- Critical CSS inlined in `<head>`
- Non-critical CSS loaded async
- JavaScript bundled and tree-shaken
- Images optimized (WebP with fallbacks)
- Preconnect to required origins
- Proper resource hints (preload, prefetch)

### Step 4: Quality Assurance
Verify the template meets all benchmarks using `browser`:
```
Start browser → navigate to file → snapshot for visual check
```

### Step 5: Generate Documentation
Create README.md with:
- Setup instructions
- Customization guide
- Performance metrics
- Component documentation

## Design Principles

### Solid Design System (No AI Slop)
- **No gradients or glassmorphism** as default
- Professional color palettes with 4.5:1+ contrast
- Maximum 2 typefaces per template
- Consistent spacing system (4px base grid)
- GPU-accelerated animations only
- Skeleton states for loading
- Progressive enhancement

### Animation System
```css
/* Use only compositor-friendly properties */
.animate-in {
  transform: translateY(20px);
  opacity: 0;
  transition: transform 0.6s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.6s ease;
}
.animate-in.visible {
  transform: translateY(0);
  opacity: 1;
}

/* Respect prefers-reduced-motion */
@media (prefers-reduced-motion: reduce) {
  .animate-in { transition: none; opacity: 1; transform: none; }
}
```

## Code Quality Standards

- **TypeScript**: 100% type safety when applicable
- **Accessibility**: WCAG 2.1 AA compliance
- **SEO**: 90+ Lighthouse score
- **Security**: No XSS or injection vulnerabilities
- **Browser Support**: Chrome, Firefox, Safari, Edge (last 2 versions)

## Advanced Modules

### Scroll Animations
Intersection Observer-based with GPU acceleration.

### Performance Monitoring
```javascript
// Core Web Vitals tracking
new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    console.log(entry.name, entry.startTime);
  }
}).observe({ entryTypes: ['largest-contentful-paint', 'layout-shift'] });
```

### AI-Enhanced Generation
Use AI to:
- Generate contextually appropriate content
- Optimize copy for conversion
- Suggest color palettes based on brand
- Create responsive component variations

## Tools Used
- **write**: Generate template files (HTML, CSS, JS, config)
- **read**: Read existing codebases for analysis
- **edit**: Modify and optimize existing templates
- **browser**: Preview and test generated templates
- **image_generate**: Create placeholder images and assets
- **web_search**: Research design trends and best practices

## Competitive Advantages

- Real performance optimization (not vibe-based)
- Business-impact focused (conversion, engagement)
- Professional design without AI-generated slop
- Complete developer tooling (TypeScript, configs)
- Measurable results with tracking built in

## Best Practices

1. **Mobile-first** — design for smallest screens first
2. **Performance budget** — set and enforce size limits
3. **Accessibility first** — build in, don't bolt on
4. **Real content** — use meaningful text, not lorem ipsum
5. **Test on real devices** — use browser tool for preview
