# JSON File Database (Zero-Dependency)

## Pattern

```ts
// lib/db.ts
import fs from 'fs'
import path from 'path'

const dataDir = path.join(process.cwd(), 'data')
const waitlistPath = path.join(dataDir, 'waitlist.json')

// Initialize on module load
if (!fs.existsSync(dataDir)) fs.mkdirSync(dataDir, { recursive: true })
if (!fs.existsSync(waitlistPath)) fs.writeFileSync(waitlistPath, '[]')

export function getWaitlistCount(): number {
  try {
    const data = fs.readFileSync(waitlistPath, 'utf8')
    return JSON.parse(data).length
  } catch {
    return 0
  }
}

export interface WaitlistEntry {
  email: string
  name: string
  phone?: string
  source: string
  createdAt: string
}

export function addToWaitlist(email: string, name: string, phone?: string) {
  try {
    const data = fs.readFileSync(waitlistPath, 'utf8')
    const list: WaitlistEntry[] = JSON.parse(data)
    
    if (list.some((e) => e.email === email)) {
      return { success: false, error: 'Email already registered' }
    }
    
    const entry: WaitlistEntry = {
      email,
      name,
      phone,
      source: 'landing',
      createdAt: new Date().toISOString(),
    }
    
    list.push(entry)
    fs.writeFileSync(waitlistPath, JSON.stringify(list, null, 2))
    
    return { success: true, count: list.length, message: 'Welcome to the waitlist' }
  } catch (err) {
    return { success: false, error: 'Failed to save' }
  }
}
```

## When to Use

- **Landing page waitlists** - Low traffic, no auth needed
- **Prototypes/MVPs** - Zero setup, zero cost
- **Serverless/Edge** - Works on Vercel, Netlify, Cloudflare
- **Single-instance apps** - No concurrent write conflicts

## When NOT to Use

- High concurrent writes (race conditions)
- Multiple server instances (file locking issues)
- Need for queries/filtering (use SQLite/better-sqlite3)
- Production scale > 100 req/s

## Alternatives for Scale

| Tool | Use Case |
|------|----------|
| `better-sqlite3` | Local SQLite, sync, fast |
| `vercel/postgres` | Serverless Postgres on Vercel |
| `upstash/redis` | Edge-compatible Redis |
| `prisma` + `planetscale` | Type-safe ORM + MySQL |