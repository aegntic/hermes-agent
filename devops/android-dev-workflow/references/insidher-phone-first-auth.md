# Insidher Phone-First Auth Pattern

**Session:** 2026-07-11  
**Location:** `landing/src/app/page.tsx` (form) + `luxe-agent/app/src/main/java/.../SignUpScreen.kt`

---

## Principle

**Phone number is the primary identity. Email is optional fallback.**

This matches how the native Android app works (SignUpScreen.kt) and ensures the SMS agent can reach every user.

---

## Sign-Up Form Fields (Landing + App)

| Field | Required | Notes |
|-------|----------|-------|
| **Full Name** | ✅ | Display name for receptionist |
| **Phone Number** | ✅ | E.164 format (+15551234567) — primary key |
| **Email** | ❌ (toggle) | Optional backup / notification channel |
| **Password** | ✅ | Vault encryption key |

---

## Landing Page Form (Next.js)

```tsx
// page.tsx
<form onSubmit={handleSubmit}>
  <input name="name" required placeholder="Your name" />
  <input name="email" type="email" required placeholder="you@domain.com" />
  <input name="phone" type="tel" placeholder="+1 555 123 4567" />
  <button type="submit">Join Waitlist</button>
</form>
```

- Phone uses `type="tel"` for mobile keyboard
- Email required on landing (for waitlist contact); app makes it optional toggle

---

## App SignUpScreen (Kotlin)

```kotlin
// SignUpScreen.kt
var name by remember { mutableStateOf("") }
var phoneNumber by remember { mutableStateOf("") }
var email by remember { mutableStateOf("") }
var showEmail by remember { mutableStateOf(false) }  // toggle

// Validation: name + phone REQUIRED
if (name.isBlank() || phoneNumber.isBlank()) {
    errorMessage = "Name and phone number are required."
}

// Vault email: real email if provided, else synthetic
val vaultEmail = if (showEmail && email.isNotBlank()) {
    email.lowercase().trim()
} else {
    "user_${phoneNumber.replace(Regex("[^0-9]"), "")}@insidher.local"
}
vault.registerUser(vaultEmail, name.trim(), password)
```

---

## Vault Storage

| Key | Value |
|-----|-------|
| `active_user` | Synthetic or real email (login token) |
| `clients` table | `id = email`, `phone_number` column populated |

---

## Synthetic Email Format

```
user_<digits-only-phone>@insidher.local
```

Example: `user_15551234567@insidher.local`

- Guarantees uniqueness per phone
- Never collides with real emails
- Never sent to — purely internal vault key

---

## Login Flow

1. User enters email OR phone on LoginScreen
2. If phone entered → normalize to synthetic email → `vault.verifyUser(syntheticEmail, password)`
3. Session key = email (synthetic or real)

---

## Benefits

| Benefit | How |
|---------|-----|
| SMS agent works for 100% of users | Phone is mandatory |
| No "forgot email" lockout | Phone → synthetic email deterministic |
| Email still supported | Optional toggle, real email stored if given |
| Zero frictionless friction than email-only | Phone keyboard native, no domain validation |
| Works offline/airplane | Synthetic email computable client-side |

---

## Implementation Notes

- **Normalization**: `phone.replace(Regex("[^0-9]"), "")` → digits only
- **E.164 display**: `+1${digits}` for US/Canada (configurable per region)
- **Validation**: `Patterns.PHONE.matcher(phone).matches()` on Android; `type="tel"` + `pattern="[+]?[0-9\s-]{10,}"` on web
- **Migration**: If user later adds email → update `clients` row, keep synthetic as alias

---

## Related Files

| File | Role |
|------|------|
| `luxe-agent/.../SignUpScreen.kt` | Android implementation |
| `landing/src/app/page.tsx` | Web waitlist form |
| `luxe-agent/.../EncryptedVault.kt` | `registerUser`, `getOrCreateClient` |
| `luxe-agent/.../LoginScreen.kt` | Phone/email login |