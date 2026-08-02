# Cloudflare Email Workers

## Overview

Email Workers let you process incoming emails with Cloudflare Workers — run custom logic, modify, forward, or reject emails programmatically.

## Key Differences from Email Routing Rules

| Feature | Email Routing Rules | Email Workers |
|---------|---------------------|---------------|
| Forward to static email | ✅ | ✅ (via `message.forward()`) |
| Custom logic/processing | ❌ | ✅ (full Worker code) |
| Reply to sender | ❌ | ✅ (via `message.reply()`) |
| Modify headers/content | ❌ | ✅ |
| Drop silently | ✅ (drop action) | ✅ (just don't forward) |

## Setup

1. Go to **Compute > Email Service > Email Routing**
2. Select domain → **Routing Rules** tab
3. Create rule: Match → **Send to Worker** → select your Worker

## Example Worker

```typescript
// src/index.ts
import { EmailMessage } from "cloudflare:email";

export default {
  async email(message: EmailMessage, env: Env, ctx: ExecutionContext): Promise<void> {
    const { from, to, headers } = message;
    const subject = headers.get("subject") || "";

    // Example: Auto-reply to support@
    if (to.includes("support@")) {
      const reply = new EmailMessage(
        `support@${YOUR_DOMAIN}`,
        from,
        `Thanks for contacting support!\n\nSubject: ${subject}\n\nWe'll get back to you soon.`
      );
      await message.reply(reply);
      await message.forward("support-team@company.com");
    } else {
      // Default: forward to admin
      await message.forward("admin@company.com");
    }
  },
} satisfies ExportedHandler<Env>;
```

## Wrangler Config

```toml
# wrangler.toml
name = "email-processor"
main = "src/index.ts"
compatibility_date = "2024-01-01"
compatibility_flags = ["nodejs_compat"]  # needed for mimetext
```

## Deploy

```bash
npx wrangler deploy
```

## Required Permissions

Same as Email Routing + **Workers: Edit** (for deployment).

---

## Reference

- [Route emails with Workers](https://developers.cloudflare.com/email-service/get-started/route-emails/#route-to-workers)
- [Email Workers examples](https://github.com/cloudflare/email-routing-examples)