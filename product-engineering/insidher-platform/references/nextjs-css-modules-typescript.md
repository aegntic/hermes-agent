# Next.js 14 + CSS Modules + TypeScript — Patterns & Fixes

## The Core Issue

React's `CSSProperties` type defines `textAlign`, `flexDirection`, `justifyContent`, etc. as **literal union types** (e.g., `'center' | 'left' | 'right' | ...`), not `string`. Inline style objects with raw string values fail type-check.

```tsx
// ❌ Fails: "Type 'string' is not assignable to type 'TextAlign | undefined'"
<div style={{ textAlign: 'center', flexDirection: 'column' }} />

// ✅ Works: CSS Modules
<div className={styles.hero} />
```

## Solution: CSS Modules

```tsx
import styles from './page.module.css'

<div className={styles.hero}>
  <h1 className={styles.title}>Title</h1>
</div>
```

```css
/* page.module.css */
.hero {
  text-align: center;
  display: flex;
  flex-direction: column;
}
```

## If You Must Use Inline Styles

```tsx
import type { CSSProperties } from 'react'

const styles: Record<string, CSSProperties> = {
  hero: {
    textAlign: 'center',
    flexDirection: 'column',
    maxWidth: '720px',
    margin: '0 auto',
  } as CSSProperties,  // or define with proper literal types
}
```

Or explicitly type each value:
```tsx
const styles = {
  hero: {
    textAlign: 'center' as const,
    flexDirection: 'column' as const,
  },
}
```

## Next.js 14 + CSS Modules Setup

```js
// next.config.js
module.exports = { reactStrictMode: true }
```

```json
// package.json
{
  "dependencies": {
    "next": "14.2.0",
    "react": "18.3.0",
    "react-dom": "18.3.0"
  }
}
```

```json
// tsconfig.json
{
  "compilerOptions": {
    "moduleResolution": "bundler",
    "jsx": "preserve",
    "paths": { "@/*": ["./src/*"] }
  }
}
```

## Client Component Requirement

Any component using `useState`, `useEffect`, or event handlers **must** have `'use client'` at the top:

```tsx
'use client'

import { useState, useEffect } from 'react'
import styles from './page.module.css'

export default function LandingPage() { ... }
```

## CSS Module Patterns

```css
/* page.module.css */
.main { min-height: 100vh; background: #0C0C0E; color: #F5F0E6; }
.hero { max-width: 720px; margin: 0 auto; padding: 64px 24px; text-align: center; }
.title { font-size: clamp(36px, 6vw, 56px); font-weight: 200; line-height: 1.15; }
.stats { display: flex; justify-content: center; gap: 48px; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 24px; }
.card { background: #141210; border: 1px solid #E8D9C015; border-radius: 16px; padding: 32px; }
```

## Build Command

```bash
cd landing && npm run build  # Production build
cd landing && npm run dev    # Dev server (port 3000)
```

## Common Errors & Fixes

| Error | Fix |
|-------|-----|
| `Module not found: '@/lib/db'` | Use relative path: `../../../lib/db` or ensure `paths: @/*` in tsconfig |
| `textAlign: 'center'` type error | Use CSS Modules or cast: `style={styles.hero as CSSProperties}` |
| `useEffect` in Server Component | Add `'use client'` directive |
| CSS not applying in dev | Check `import styles from './page.module.css'` path |