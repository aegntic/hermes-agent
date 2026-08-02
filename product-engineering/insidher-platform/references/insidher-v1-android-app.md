# Insidher v1 — `:android-app` (device SMS gateway)

## Layout

```
insidher-v1/
├── contracts/          # shared kotlinx-serialization types
├── core/               # orchestrator / workers (JVM)
├── android-app/        # owner-phone SMS channel + Compose UI
└── workers-backend/    # Cloudflare Workers (Hono + D1 + ECDSA auth)
```

Default backend base URL on emulator: `http://10.0.2.2:8788`.

Verify:

```bash
cd insidher-v1
./gradlew :android-app:test
./gradlew :android-app:assembleDebug
```

## Package map (m0)

```
com.thresholdinc.insidher/
├── InsidherApp / MainActivity
├── auth/   SignedRequest (pure), DeviceKeyStore (AndroidKeyStore)
├── sms/    SmsParser (pure), SmsReceiver, SmsSender
├── net/    BackendClient, ApiModels
├── data/   ThreadRepository (in-memory), AppPrefs
├── work/   PollWorker (WorkManager 15m)
└── ui/     Onboarding, Conversation list/detail, Theme
```

## ECDSA device auth (must match Workers)

Backend (`workers-backend/src/auth/device-auth.ts`) signs:

```
METHOD\npath\nquery\ntimestamp\nnonce\nbodyHash
```

- `bodyHash` = hex SHA-256 of raw body bytes (`""` for GET).
- Headers: `X-Device-Id`, `X-Timestamp`, `X-Nonce`, `X-Signature` (base64).
- Timestamp window: 5 minutes; nonces replay-checked server-side.
- Public key: **SPKI base64**, curve **P-256**.
- WebCrypto `ECDSA` + `SHA-256` expects **IEEE P1363** signature (`r||s`, 64 bytes).

**Pitfall**: Android `Signature.getInstance("SHA256withECDSA")` returns **DER**. Convert with `SignedRequest.derToRawP1363(der)` before base64 — otherwise verify always fails.

Register is **public**:

```http
POST /api/auth/register
{ "deviceId": "...", "publicKey": "<SPKI b64>", "deviceName": "optional" }
```

Note: Kotlin contract `DeviceRegistrationRequest` only has `publicKey`/`deviceName` — wire body still needs `deviceId` for Workers.

## Inbound / outbound SMS flow

| Direction | Path |
|-----------|------|
| Inbound on phone | `SmsReceiver` → `SmsParser.batchByOrigin` → `POST /webhook/sms` (public) |
| Outbound poll | `PollWorker` → `GET /api/devices/:id/outbound` (signed) → `SmsSender` → `POST .../delivered` |

- Multipart PDUs: same origin → concatenate bodies; keep min timestamp.
- Truncate body to **1600** chars (backend limit).
- Use `goAsync()` + finish when forwarding off main thread.
- ponytail: in-memory `ThreadRepository` — Room when offline durability matters.

## BackendClient testability

- Pure: `SignedRequest`, `SmsParser`, `ThreadRepository` unit-tested on JVM.
- Inject `signer: (method, path, query, body) -> headers` on `BackendClient` so HTTP tests do not need Keystore.
- Do **not** add MockWebServer unless HTTP contract tests are required; keep deps flat.

## Cleartext emulator HTTP

Manifest: `android:usesCleartextTraffic="true"` + `res/xml/network_security_config.xml` allowing `10.0.2.2`, `localhost`, `127.0.0.1`.

## Compose surface (m0 minimum)

1. Onboarding — persona name/tone → create persona (or offline prefs fallback).
2. Thread list — signed `GET /api/threads`.
3. Thread detail — messages + Approve/Reject when `HUMAN_REVIEW`.

Runtime SMS permissions requested in `MainActivity`.

## Commit hygiene

- Stage only `insidher-v1/android-app/**` when mission is m0-android-app.
- Author when requested: `@aegntic <hello@aegntic.com>`.
- Message style: `feat(android): … (m0)`.
