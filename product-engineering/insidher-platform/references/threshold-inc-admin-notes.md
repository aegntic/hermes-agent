# THRESHOLD-INC / admin session notes (2026-07-15)

## Layout
- Root: `/home/ae/AE/02_Showcase/THRESHOLD-INC/admin` (renamed from `insidher-admin`)
- Sibling: `../studio` only (Muse). No `insidher-studio` clone.

## Live nav (LuxeThresholdApp)
6 tabs: Onboard / Clients / Bookings / Profile / Active Ads / Draft Ads.
Tabs 4 and 5 both mount `AdsScreen`. Anita is not a bottom tab yet.
Auth: Splash → Onboarding → Login|SignUp (phone-first) / Forgot / Privacy / Terms → MainApp.

## Honest MVP gaps
- Vault: Keystore key created; SQLCipher passphrase still fixed demo string; passwords plaintext; onUpgrade drop-all.
- SmsReceiver: Inquiry + Anita draft only; no vault write yet.
- SmsRepository: phone via `normalizePhone(client.email)`.
- OnDeviceAnita: same keyword rules as "cloud" path.
- package/*.apk and *.aab are multi-byte placeholders — not installable.

## Do not
- Revive third project tree under THRESHOLD-INC
- Conflate Muse studio product code with Insidher admin
