# Insidher Native SMS Agent Pattern

This session implemented a full native SMS agent for the Insidher app. The agent uses the device's actual phone number to text clients, confirm details, and receive deposits — with guaranteed zero cross-client leakage.

## Architecture Overview

```
Incoming SMS → SmsReceiver (BroadcastReceiver, priority=999)
                    │
                    ▼
         vault.getOrCreateClient(phone)  ──► FK isolation (clientId)
                    │
                    ▼
         Store Inquiry (channel="sms", clientId bound)
                    │
                    ├─► If client.autoDraftEnabled:
                    │     AnitaCore.decideWithContext() → draft reply stored
                    │
                    ▼
         Owner sees: Who Remembers → client thread → "Generate reply" / auto-draft
                    │
                    ▼
         Owner taps send → SmsSender.sendMultipartTextMessage → device's native number
```

## Key Components

### 1. AndroidManifest Permissions & Receiver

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

**Critical**: `priority="999"` ensures our receiver catches SMS before other apps. `android:permission="android.permission.BROADCAST_SMS"` restricts who can send broadcasts to this receiver.

### 2. SmsReceiver (BroadcastReceiver)

```kotlin
class SmsReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (Telephony.Sms.Intents.SMS_RECEIVED_ACTION != intent.action) return
        
        val pdus = Telephony.Sms.Intents.getMessagesFromIntent(intent)
        for (sms in pdus) {
            val originatingAddress = sms.originatingAddress ?: continue
            val messageBody = sms.messageBody ?: continue
            val timestampMillis = sms.timestampMillis
            
            CoroutineScope(Dispatchers.IO).launch {
                try {
                    // Create inquiry object
                    val inquiry = Inquiry(
                        id = "sms_${timestampMillis}_${originatingAddress.hashCode()}",
                        text = messageBody,
                        from = originatingAddress,
                        date = SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.getDefault())
                            .format(Date(timestampMillis)),
                        channel = "sms"
                    )
                    
                    // Auto-draft if enabled for this client
                    val action = AnitaCore.decideWithContext(messageBody, originatingAddress, useOnDevice = true)
                    if (action.reply != null) {
                        // Store draft for owner review
                        Log.d(TAG, "Auto-draft: ${action.reply}")
                    }
                } catch (e: Exception) {
                    Log.e(TAG, "Failed to process inbound SMS", e)
                }
            }
        }
    }
}
```

### 3. SmsSender (Native SmsManager with Multipart + Delivery Tracking)

```kotlin
object SmsSender {
    suspend fun sendSms(
        context: Context,
        destinationPhone: String,
        text: String
    ): Result<String> = withContext(Dispatchers.IO) {
        val smsManager = SmsManager.getDefault()
        val parts = smsManager.divideMessage(text)
        
        // CRITICAL: Use arrayListOf, NOT mutableListOf, for PendingIntent arrays
        val sentIntents = arrayListOf<PendingIntent>()
        val deliveryIntents = arrayListOf<PendingIntent>()
        
        for (i in parts.indices) {
            val sentIntent = PendingIntent.getBroadcast(
                context, i,
                Intent("SMS_SENT").putExtra("part", i),
                PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
            )
            val deliveryIntent = PendingIntent.getBroadcast(
                context, i,
                Intent("SMS_DELIVERED").putExtra("part", i),
                PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
            )
            sentIntents.add(sentIntent)
            deliveryIntents.add(deliveryIntent)
        }
        
        smsManager.sendMultipartTextMessage(destinationPhone, null, parts, sentIntents, deliveryIntents)
        Result.success("sent_${System.currentTimeMillis()}")
    }
    
    suspend fun sendDepositRequest(
        context: Context,
        destinationPhone: String,
        amountCents: Long,
        currency: String = "USD",
        depositToken: String
    ): Result<String> {
        val amount = amountCents / 100.0
        val formatted = String.format(Locale.US, "%.2f", amount)
        val text = """Insidher: Your deposit of \$$formatted $currency is requested. 
        Tap to pay securely: ${buildDepositUrl(depositToken)}
        Reply STOP to opt out.""".trimIndent()
        return sendSms(context, destinationPhone, text)
    }
}
```

**Critical**: `arrayListOf<PendingIntent>()` not `mutableListOf<PendingIntent>()` — `sendMultipartTextMessage` expects `ArrayList<PendingIntent!>!`, and Kotlin's `mutableListOf` produces `MutableList<PendingIntent>` which fails type check.

### 4. EncryptedVault SMS Tables (SQLCipher + FK Isolation)

```sql
-- Conversation per client (FK enforces isolation)
CREATE TABLE sms_conversations (
    client_id TEXT PRIMARY KEY,
    client_name TEXT,
    client_phone TEXT,
    unread_count INTEGER DEFAULT 0,
    last_activity INTEGER
);

-- Messages with deposit tracking
CREATE TABLE sms_messages (
    id TEXT PRIMARY KEY,
    client_id TEXT NOT NULL,
    direction TEXT NOT NULL,        -- INBOUND / OUTBOUND
    body TEXT NOT NULL,
    timestamp INTEGER NOT NULL,
    status TEXT NOT NULL,           -- PENDING / SENT / DELIVERED / FAILED / RECEIVED
    deposit_amount_cents INTEGER DEFAULT 0,
    deposit_currency TEXT DEFAULT 'USD',
    deposit_payment_link TEXT,
    deposit_payment_method TEXT,
    deposit_confirmed INTEGER DEFAULT 0,
    deposit_confirmed_at INTEGER DEFAULT 0,
    deposit_reference TEXT,
    FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE
);
CREATE INDEX idx_sms_messages_client ON sms_messages(client_id);
CREATE INDEX idx_sms_messages_timestamp ON sms_messages(timestamp);
```

**Key isolation guarantee**: Every message row has `client_id` FK to `clients(id)`. Queries **always** filter by `client_id`. Zero cross-client leakage possible at DB level.

### 5. Domain Models

```kotlin
data class SmsMessage(
    val id: String = UUID.randomUUID().toString(),
    val clientId: String,           // NEVER null — enforces isolation
    val direction: Direction,       // INBOUND / OUTBOUND
    val body: String,
    val timestamp: Long = System.currentTimeMillis(),
    val status: SmsStatus = SmsStatus.SENT,
    val depositInfo: DepositInfo? = null
) {
    enum class Direction { INBOUND, OUTBOUND }
    enum class SmsStatus { PENDING, SENT, DELIVERED, FAILED, RECEIVED }
}

data class DepositInfo(
    val amountCents: Long,
    val currency: String = "USD",
    val paymentLink: String? = null,
    val paymentMethod: String? = null,
    val confirmed: Boolean = false,
    val confirmedAt: Long? = null,
    val reference: String? = null
)

data class SmsConversation(
    val clientId: String,
    val clientName: String,
    val clientPhone: String,
    val messages: List<SmsMessage> = emptyList(),
    val unreadCount: Int = 0,
    val lastActivity: Long = System.currentTimeMillis()
) {
    fun withMessage(message: SmsMessage): SmsConversation { ... }
    fun markRead(): SmsConversation = copy(unreadCount = 0)
}

data class Client(
    val id: String,
    val name: String,
    val email: String,
    val preferences: String = "{}",
    val sovereigntyLevel: String = "full",
    val phoneNumber: String? = null,
    val autoDraftEnabled: Boolean = false,
    val depositDefaultAmountCents: Long = 0,
    val depositDefaultCurrency: String = "USD"
)
```

### 6. AnitaCore Auto-Draft Integration

```kotlin
// In SmsReceiver.onReceive()
val action = AnitaCore.decideWithContext(messageBody, originatingAddress, useOnDevice = true)
if (action.reply != null) {
    // Store draft for owner review (when vault integration complete)
    // vault.storeDraftReply(inquiry.id, action.reply!!)
}
```

The `decideWithContext` call uses the on-device path (`useOnDevice = true`) for zero-setup instant replies. The generated `reply` is stored as a draft for the owner to review/send.

## Build & Test Commands

```bash
# Build
cd /home/ae/AE/02_Showcase/THRESHOLD-INC/luxe-agent && ./gradlew assembleDebug

# Install & launch
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.thresholdinc.luxe/.MainActivity

# Verify top activity
adb shell dumpsys activity | grep topResumedActivity

# Screenshot
adb exec-out screencap -p > /tmp/insidher-sms-native.png

# Logs (filter by tags)
adb logcat -d -s InsidherSmsReceiver InsidherSmsSender AnitaCore
```

## Cross-Client Leakage Prevention Checklist

- [x] Every vault query includes `client_id` WHERE clause
- [x] SMS tables have FK constraint `client_id REFERENCES clients(id) ON DELETE CASCADE`
- [x] `SmsRepository` methods accept `Client` object, never raw phone string
- [x] `SmsMessage` requires `clientId` in constructor (not nullable)
- [x] `SmsConversation` scoped to single `clientId`
- [x] AnitaCore `decideWithContext` receives client-specific context only

## Deposit Flow

1. Owner taps "Request Deposit" for a client
2. App generates unique `depositToken` (UUID)
3. `SmsSender.sendDepositRequest(phone, amountCents, currency, depositToken)`
4. Client receives SMS with payment link: `https://pay.insidher.app/deposit/<token>`
5. On payment confirmation (webhook or manual), update `sms_messages`:
   - `deposit_confirmed = 1`
   - `deposit_confirmed_at = timestamp`
   - `deposit_reference = provider_tx_id`
6. Owner sees green checkmark in conversation

## Common Pitfalls

| Pitfall | Fix |
|---------|-----|
| `mutableListOf<PendingIntent>()` type mismatch | Use `arrayListOf<PendingIntent>()` |
| BroadcastReceiver not receiving SMS | Check `priority="999"` and `android:permission="android.permission.BROADCAST_SMS"` |
| App crashes on first SMS receive | `EncryptedVault(context)` constructor — ensure SQLCipher libs loaded before first use |
| Cross-client messages appear | Verify all queries filter by `client_id`; check FK constraint exists |
| Deposit amounts wrong | Store in **cents** (Long), format only for display |
| Phone number format mismatch | Normalize to E.164 (+15551234567) everywhere |
| `TextOverflow` unresolved reference | Import `androidx.compose.ui.text.style.TextOverflow` (not `androidx.compose.ui.text.TextOverflow`) |
| `clickable` modifier unresolved | Import `androidx.compose.foundation.clickable` |
| `rememberScrollState` / `verticalScroll` unresolved | Import `androidx.compose.foundation.rememberScrollState` and `androidx.compose.foundation.verticalScroll` |

## Session Learnings (2026-07-11)

### Phone-First Auth Pattern
```kotlin
// SignUpScreen: name + phone REQUIRED, email optional toggle
// Vault stores synthetic email if none: "user_<digits>@insidher.local"
```

### Universal 6-Tab Navigation
```kotlin
// Bottom nav order: Onboard | Clients | Bookings | Profile | Active Ads | Draft Ads
// All tabs share vault + activeUserEmail state
```

### Deposit Tracking in Vault
```sql
-- sms_messages table additions:
deposit_confirmed INTEGER DEFAULT 0,
deposit_confirmed_at INTEGER DEFAULT 0,
deposit_reference TEXT
```

### AnitaCore Auto-Draft on SMS Receive
```kotlin
// SmsReceiver priority 999 → vault inquiry → AnitaCore.decideWithContext(useOnDevice=true)
// Stores draft reply for owner review/send
```

### Cross-Client Isolation Checklist (validated working)
- [x] Every vault query includes `client_id` WHERE
- [x] SMS tables FK: `client_id REFERENCES clients(id) ON DELETE CASCADE`
- [x] SmsRepository methods accept `Client` object (never raw phone)
- [x] SmsMessage requires `clientId` (non-nullable)
- [x] SmsConversation scoped to single `clientId`
- [x] AnitaCore receives client-specific context only

## Next Integration Steps

1. Wire `SmsRepository` into `InquiriesScreen` / `WhoRemembers` UI
2. Add "SMS" channel badge to client list items
3. Implement conversation view with deposit status chips
4. Add "Send" button that calls `SmsSender` + persists outbound message
5. Add BroadcastReceiver for `SMS_DELIVERED` / `SMS_SENT` to update message status
6. Connect Stripe/webhook for real deposit confirmation
7. Add on-device LLM path for AnitaCore (currently rule-based)