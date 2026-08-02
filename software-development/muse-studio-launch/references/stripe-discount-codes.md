# Custom Discount Codes (100% off)

## Pattern: Dynamic Coupon for One-Off Codes
When a specific promo code (e.g. "DEVSLUTS27") must grant 100% off without pre-creating coupons in the Stripe dashboard:

1. Add optional `discountCode` field in the booking UI (page.tsx).
2. Forward it in the checkout POST body (after file upload produces jobId).
3. In `createCheckoutSession(email, metadata, discountCode?)`:
   - If `discountCode === "DEVSLUTS27"`, call `stripe.coupons.create({ percent_off: 100, duration: "once", name: "DEVSLUTS27" })`
   - Pass `discounts: [{ coupon: coupon.id }]` to `checkout.sessions.create(...)`
4. The session becomes $0 for that code.

## UI Addition (minimal)
After the face reference previews block, before the commission button:
```tsx
<div className="mb-6">
  <label className="block text-[10px] tracking-[3px] text-[#c5a46e] mb-2">DISCOUNT CODE</label>
  <input
    type="text"
    value={discountCode}
    onChange={(e) => setDiscountCode(e.target.value)}
    placeholder="DEVSLUTS27"
    className="input w-full px-6 py-4 rounded-2xl text-[15px] placeholder:text-[#f5f5f5]/40"
  />
</div>
```

## Route + Lib Wiring
- `/api/checkout/route.ts`: destructure `discountCode`, forward as third arg.
- `lib/stripe.ts`: extend signature, conditional coupon creation + discounts spread.

## Pitfalls
- Do **not** use invented future apiVersions (e.g. "2026-06-24.dahlia") — they break client init. Use a real current version like "2024-06-20".
- Coupon creation happens at checkout time (fine for dev/test codes). For production promos, prefer pre-created Promotion Codes + `allow_promotion_codes: true`.
- The discount applies server-side; UI price label stays $299 until keys + real session.

## Verification
With real keys: enter code → Stripe Checkout shows $0 total → `checkout.session.completed` still fires with metadata (jobId preserved).

See main SKILL.md Stripe section and verification checklist.
