---
name: telegram-mini-app
description: Build Telegram Mini Apps (TWA) — lightweight web apps embedded in Telegram via WebApp SDK. Covers serving HTML from Next.js, bot webhook setup, mini app registration, and the integration patterns that differ from standard web development.
---

# Telegram Mini App (TWA) Development

## When to use this skill

- Building a Telegram Mini App that wraps or supplements an existing web dashboard
- Adding a `/dashboard` or similar command to a Telegram bot that opens a web view
- Serving a standalone HTML page from a Next.js app for Telegram embedding
- Setting up Telegram bot webhooks that return inline keyboard buttons with `web_app` type

## Architecture

Two separate concerns:

1. **Webhook handler** (`/api/tg/webhook/route.ts`) — Receives Telegram bot updates, handles commands, sends messages with inline `web_app` buttons
2. **Mini app server** (`/api/tg/serve/route.ts`) — Serves the HTML that loads inside Telegram's WebView

The mini app URL and the webhook URL are different endpoints. The mini app URL goes in `@BotFather → Bot Settings → Menu Button` or in inline keyboard `web_app` buttons.

## Serving the Mini App HTML

**CRITICAL: Do NOT use `page.tsx` for the mini app.** Next.js prerendering will fail with "The default export is not a React Component" if the page doesn't export a React component. Instead, serve static HTML via a route handler:

```typescript
// src/app/api/tg/serve/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { readFileSync, existsSync } from 'fs'
import { join } from 'path'

export async function GET(request: NextRequest) {
  const filePath = join(process.cwd(), 'public', 'tg-miniapp.html')
  if (!existsSync(filePath)) {
    return NextResponse.json({ error: 'Not found' }, { status: 404 })
  }
  const html = readFileSync(filePath, 'utf-8')
  return new NextResponse(html, {
    headers: {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': 'no-cache, no-store, must-revalidate',
      'X-Frame-Options': 'ALLOWALL',
      'Content-Security-Policy': "frame-ancestors *",
    },
  })
}
```

**Required headers for Telegram embedding:**
- `X-Frame-Options: ALLOWALL` — Without this, Telegram can't iframe the page
- `Content-Security-Policy: frame-ancestors *` — CSP equivalent for modern browsers
- `Cache-Control: no-cache` — During development at least; Telegram caches aggressively

## Telegram Web App JS SDK

Load from `https://telegram.org/js/telegram-web-app.js`. Always wrap init in try/catch — the app should still work when opened standalone (not inside Telegram):

```javascript
let tg = null
try {
  if (window.Telegram?.WebApp) {
    tg = window.Telegram.WebApp
    tg.ready()
    tg.expand()
    tg.setHeaderColor('#0a0e17')
    tg.setBackgroundColor('#0a0e17')
  }
} catch(e) { /* standalone mode */ }
```

Key SDK calls:
- `tg.ready()` — Tell Telegram the app is ready (required before other calls)
- `tg.expand()` — Expand to full screen height
- `tg.setHeaderColor()` / `tg.setBackgroundColor()` — Match your theme
- `tg.HapticFeedback.impactOccurred('light')` — Haptic on interactions
- `tg.BackButton.show()` / `tg.BackButton.onClick()` — Native back button
- `tg.close()` — Close the mini app

## Bot Webhook Handler

```typescript
// src/app/api/tg/webhook/route.ts
const BOT_TOKEN = process.env.TELEGRAM_BOT_TOKEN

export async function POST(request: Request) {
  const body = await request.json()
  const message = body.message
  const callback = body.callback_query

  if (callback) {
    // Handle inline button presses
    await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/answerCallbackQuery`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ callback_query_id: callback.id })
    })
    return NextResponse.json({ ok: true })
  }

  if (!message?.text) return NextResponse.json({ ok: true })

  const chatId = message.chat.id
  const text = message.text.trim().toLowerCase()

  if (text === '/start') {
    await sendMessage(chatId, 'Welcome!', {
      reply_markup: {
        inline_keyboard: [[{
          text: 'Open Dashboard',
          web_app: { url: MINI_APP_URL }
        }]]
      }
    })
  }
  // ... other commands
}

async function sendMessage(chatId, text, extra) {
  await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id: chatId, text, parse_mode: 'HTML', ...extra })
  })
}
```

## Inline Keyboard with Web App Button

The key pattern — `web_app` type buttons open the mini app:

```json
{
  "inline_keyboard": [[{
    "text": "📊 Open Dashboard",
    "web_app": { "url": "https://your-domain.com/api/tg/serve" }
  }]]
}
```

## Summary Endpoint Pattern

For mobile mini apps, combine multiple API calls into one endpoint to reduce round-trips:

```
GET /api/tg/summary → { agent, recentDecisions, recentTrades, wallets, stats }
```

This replaces 4 separate fetches (agent, markets, trades, wallets) with 1, significantly improving load time on mobile.

## Setup Scripts

Two scripts needed after deployment (included in this skill's `scripts/` directory):

1. **`scripts/tg-setup-webhook.sh <url>`** — Registers the bot webhook with Telegram
2. **`scripts/tg-setup-miniapp.sh <url>`** — Sets the menu button to open the mini app

Both are one-time setup. Re-run if you change domains.

## Environment Variables

```
TELEGRAM_BOT_TOKEN=8797513938:AAHFLeW...
MINI_APP_URL=https://your-domain.com/api/tg/serve
NEXT_PUBLIC_BASE_URL=https://your-domain.com  # For server-side API calls in webhook
```

## Pitfalls

- **Prerendering failure**: Never use `page.tsx` for non-React HTML. Use `route.ts` + `public/` folder.
- **Missing headers**: Without `X-Frame-Options: ALLOWALL`, Telegram shows a blank screen.
- **SDK not loaded**: Always check `window.Telegram?.WebApp` before calling methods. The app should degrade gracefully for standalone access.
- **Webhook not answering callbacks**: Always call `answerCallbackQuery` or the button stays in loading state.
- **Hardcoded bot token**: Use env vars. The token in code is a fallback for development only.
- **Telegram caching**: After updating the mini app HTML, users may need to close and reopen the app to see changes. Set `Cache-Control: no-cache` during development.
