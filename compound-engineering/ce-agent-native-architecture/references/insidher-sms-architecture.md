# Insidher SMS Architecture (Agent-Native Mobile Pattern)

## Overview
This documents the native SMS agent implementation for Insidher — a private receptionist/PA app where the client-facing receptionist is customizable, the owner-facing agent is named **Anita**, and all communication flows through the device's native phone number.

## Core Architecture Principles

### 1. Per-Client Isolation (Zero Cross-Client Leakage)
Every SMS message, conversation, and deposit record is bound to exactly one `clientId` via foreign key:
- `sms_conversations.client_id` → `clients.id` (PK)
- `sms_messages.client_id` → `clients.id` (FK, ON DELETE CASCADE)
- Repository methods **always** scope queries by `clientId`
- No "global" SMS operations exist

### 2. Native SMS Channel (Device's Real Number)
- **Send**: `SmsManager.sendMultipartTextMessage()` with delivery/pending intents
- **Receive**: `BroadcastReceiver` for `Telephony.Sms.Intents.SMS_RECEIVED_ACTION` (priority 999)
- **Multipart**: Automatic segmentation for >160 chars
- **Tracking**: Per-message `PendingIntent` with `message_id` + `part` extras

### 3. AnitaCore On-Device Auto-Draft
- Rule-based engine (zero external API) generates professional reply drafts
- Triggered automatically when `client.autoDraftEnabled == true`
- Draft stored in vault (`draft_replies` table) for owner review
- Owner taps "Send" → `SmsSender` dispatches via native SMS

### 4. Deposit Flow
```kotlin
SmsSender.sendDepositRequest(
    context,
    destinationPhone = "+1555****4567",
    amountCents = 50000L,
    currency = "USD",
    depositToken = "tok_abc123"
)
```
Generates: `Insidher: Your deposit of $500.00 USD is requested. Tap to pay securely: https://pay.insidher.app/deposit/tok_abc123 Reply STOP to opt out.`

### 5. Encrypted Vault (SQLCipher + Android Keystore)
- Passphrase derived from Keystore-managed AES-256 key
- Tables: `clients`, `sms_conversations`, `sms_messages`, `draft_replies`, `inquiries`, `audit_logs`, `client_memories`
- Schema version 4 with migration
- All sensitive data at rest encrypted

## Component Map

| Component | Role | Key Methods |
|-----------|------|-------------|
| `SmsReceiver` | Inbound SMS → Inquiry + AnitaCore draft | `onReceive()` |
| `SmsSender` | Outbound native SMS (multipart + deposit) | `sendSms()`, `sendDepositRequest()` |
| `SmsRepository` | Per-client conversation CRUD + native history sync | `getOrCreateConversation()`, `sendSms()`, `markConversationRead()` |
| `EncryptedVault` | Encrypted storage + SMS tables + draft storage | `saveSmsConversation()`, `getSmsConversation()`, `storeDraftReply()` |
| `AnitaCore` | On-device decision engine | `decideWithContext()`, `generateAutoReply()` |

## Data Models

### SmsConversation (per client)
```kotlin
data class SmsConversation(
    val clientId: String,
    val clientName: String,
    val clientPhone: String,
    val messages: List<SmsMessage> = emptyList(),
    val unreadCount: Int = 0,
    val lastActivity: Long = System.currentTimeMillis()
)
```

### SmsMessage (never without clientId)
```kotlin
data class SmsMessage(
    val id: String,
    val clientId: String,        // REQUIRED - FK isolation
    val direction: Direction,    // INBOUND / OUTBOUND
    val body: String,
    val timestamp: Long,
    val status: SmsStatus,       // PENDING / SENT / DELIVERED / FAILED / RECEIVED
    val depositInfo: DepositInfo? = null
)
```

### DepositInfo (payment tracking)
```kotlin
data class DepositInfo(
    val amountCents: Long,
    val currency: String = "USD",
    val paymentLink: String?,
    val paymentMethod: String?,
    val confirmed: Boolean = false,
    val confirmedAt: Long? = null,
    val reference: String? = null
)
```

## Android Manifest Requirements

```xml
<uses-permission android:name="android.permission.SEND_SMS" />
<uses-permission android:name="android.permission.RECEIVE_SMS" />
<uses-permission android:name="android.permission.READ_SMS" />
<uses-permission android:name="android.permission.READ_PHONE_STATE" />

<receiver
    android:name=".channels.SmsReceiver"
    android:exported="true"
    android:permission="android.permission.BROADCAST_SMS">
    <intent-filter android:priority="999">
        <action android:name="android.provider.Telephony.SMS_RECEIVED" />
        <action android:name="android.provider.Telephony.SMS_DELIVER" />
    </intent-filter>
</receiver>
```

## Agent-Native Patterns Applied

1. **Parity**: Owner can send SMS via UI; Anita does same via `SmsSender` tool
2. **Granularity**: Atomic tools (`sendSms`, `getConversation`, `markRead`) compose into features
3. **Composability**: Deposit flow = `sendDepositRequest` + payment gateway deep link
4. **Emergent**: Anita auto-drafts replies for any inbound SMS matching client context
5. **Improvement**: Prompt tuning AnitaCore rules improves draft quality without code ship

## Testing Checklist

- [ ] Send SMS to emulator (`adb emu sms send +1555****4567 "test"`) → appears in Who Remembers
- [ ] Anita draft generated → stored in `draft_replies` table
- [ ] Owner taps Send → `SmsSender` dispatches via native SMS
- [ ] Delivery receipt updates message status to DELIVERED
- [ ] Deposit request sends correct amount/link format
- [ ] Two clients (+1555****1111, +1555****2222) → conversations never mix
- [ ] Vault encryption: `adb pull` db → `sqlite3` shows encrypted blobs
- [ ] App survives process death → conversations restored from vault

## Known Pitfalls & Fixes

| Issue | Fix |
|-------|-----|
| `sendMultipartTextMessage` expects `ArrayList<PendingIntent>` not `List` | Use `arrayListOf()` not `mutableListOf()` |
| BroadcastReceiver not firing on Android 13+ | Add `android:permission="android.permission.BROADCAST_SMS"` + `RECEIVE_SMS` runtime permission |
| Cross-client message bleed | Every query scoped by `clientId`; FK cascade delete on client removal |
| SQLCipher db locked on upgrade | Bump `DATABASE_VERSION`, implement `onUpgrade` with DROP/CREATE |
| Emulator SMS not received | Use `adb emu sms send` not `adb shell am broadcast` |

## Future Extensions (Agent-Native)

- **MMS support**: `Telephony.Mms` content provider for images
- **RCS detection**: Check `SmsManager.isRcsEnabled()` for rich cards
- **Scheduled sends**: WorkManager + `SmsSender` for "send at 9am"
- **AnitaCore LLM upgrade**: Swap rule engine for on-device Gemma 2B via MediaPipe
- **Webhook sync**: Optional cloud backup of conversations (encrypted)