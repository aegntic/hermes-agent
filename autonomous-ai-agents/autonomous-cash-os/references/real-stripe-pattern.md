# Real Stripe Integration Pattern

When building real payment flows in autonomous-cash-os:

1. Create `.env` with `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET`
2. Use the existing keys from `~/AE/01_Laboratory/cldcde/website/.env.local` when available
3. Implement checkout sessions + webhook handler
4. Trigger real product delivery on `checkout.session.completed`
5. Always log payment events clearly

Never simulate revenue. Real keys + real webhook = real money.