---
name: nextjs-app-router
description: Next.js 14 App Router patterns - production-ready components, API routes, TypeScript strict mode
category: web-dev
---

# Next.js 14 App Router - Production Patterns

## CSS-in-JS with TypeScript Strict

**Problem**: CSS Modules + App Router + TypeScript strict causes type errors on CSS properties (`textAlign`, `flexDirection`, etc.)

**Solution**: Inline styles with `CSSProperties` + `as const` casting:

```tsx
import type { CSSProperties } from 'react'

const styles = {
  hero: {
    maxWidth: '720px',
    margin: '0 auto',
    padding: '64px 24px 48px',
    textAlign: 'center' as const,
  } as CSSProperties,
  // ...
}

export default function Page() {
  return <section style={styles.hero}>...</section>
}
```

**Why**: `as const` narrows string literals to exact types (`'center'` not `string`), satisfying `CSSProperties` without `Record<string, CSSProperties>` wrapper.

## API Routes (App Router)

```tsx
// src/app/api/waitlist/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { addToWaitlist, getWaitlistCount } from '@/lib/db'

export async function GET() {
  return NextResponse.json({ count: getWaitlistCount() })
}

export async function POST(request: NextRequest) {
  const body = await request.json()
  const result = addToWaitlist(body.email, body.name, body.phone)
  return NextResponse.json(result)
}
```

## JSON File DB (Zero-Dependency)

```ts
// src/lib/db.ts
import fs from 'fs'
import path from 'path'

const dataDir = path.join(process.cwd(), 'data')
const waitlistPath = path.join(dataDir, 'waitlist.json')

if (!fs.existsSync(dataDir)) fs.mkdirSync(dataDir, { recursive: true })
if (!fs.existsSync(waitlistPath)) fs.writeFileSync(waitlistPath, '[]')

export function getWaitlistCount(): number {
  return JSON.parse(fs.readFileSync(waitlistPath, 'utf8')).length
}

export function addToWaitlist(email: string, name: string, phone?: string) {
  const list = JSON.parse(fs.readFileSync(waitlistPath, 'utf8'))
  if (list.some((e: any) => e.email === email)) {
    return { success: false, error: 'Email already registered' }
  }
  list.push({ email, name, phone, source: 'landing', createdAt: new Date().toISOString() })
  fs.writeFileSync(waitlistPath, JSON.stringify(list, null, 2))
  return { success: true, count: list.length, message: 'Welcome to the waitlist' }
}
```

## Build/Dev Commands

```bash
npm run build    # production build (type-checks + lint)
npm run dev      # dev server on localhost:3000
```

## Common Pitfalls

| Issue | Fix |
|-------|-----|
| `ModuleParseError: Unexpected character '@'` on `@import "tailwindcss"` | See `references/tailwind-v4-postcss-loader-chain.md` — almost always a damaged `node_modules`, not a config bug |
| `textAlign: 'center'` type error | Cast with `as const` |
| `flexDirection: 'column'` type error | Cast with `as const` |
| API route not found | Check `src/app/api/<name>/route.ts` naming |
| JSON DB not persisting | Ensure `data/` dir exists and is writable |

## References

- `references/inline-styles-typescript.md` - Full typed style object pattern
- `references/json-file-db.md` - Zero-dependency persistence pattern
- `references/waitlist-api-example.ts` - Complete waitlist endpoint
- `references/tailwind-v4-postcss-loader-chain.md` - Tailwind v4 + Next 15 dev-mode CSS parse error diagnosis (loader chain missing postcss-loader → damaged `node_modules` is the usual culprit)