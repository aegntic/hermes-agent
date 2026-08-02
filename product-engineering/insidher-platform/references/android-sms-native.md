# Android Native SMS — Sender & Receiver Patterns

## Permissions (AndroidManifest.xml)

```xml
<uses-permission android:name="android.permission.SEND_SMS" />
<uses-permission android:name="android.permission.RECEIVE_SMS" />
<uses-permission android:name="android.permission.READ_SMS" />
<uses-permission android:name="android.permission.READ_PHONE_STATE" />

<application>
    <receiver
        android:name=".channels.SmsReceiver"
        android:exported="true"
        android:permission="android.permission.BROADCAST_SMS">
        <intent-filter android:priority="999">
            <action android:name="android.provider.Telephony.SMS_RECEIVED" />
            <action android:name="android.provider.Telephony.SMS_DELIVER" />
        </intent-filter>
    </receiver>
</application>
```

## SmsReceiver — Inbound (Priority 999)

```kotlin
class SmsReceiver : BroadcastReceiver() {
    private val TAG = "InsidherSmsReceiver"

    override fun onReceive(context: Context, intent: Intent) {
        if (Telephony.Sms.Intents.SMS_RECEIVED_ACTION != intent.action) return

        val pdus = Telephony.Sms.Intents.getMessagesFromIntent(intent)
        for (sms in pdus) {
            val address = sms.originatingAddress ?: continue
            val body = sms.messageBody ?: continue
            val timestamp = sms.timestampMillis

            // Route to vault + AnitaCore on IO thread
            CoroutineScope(Dispatchers.IO).launch {
                val vault = EncryptedVault(context)
                val client = vault.getOrCreateClient(address)
                val inquiry = Inquiry(
                    id = "sms_${timestamp}_${address.hashCode()}",
                    from = address,
                    text = body,
                    date = SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.getDefault()).format(Date(timestamp)),
                    channel = "sms",
                    clientId = client.id
                )
                vault.storeInquiry(inquiry)
                vault.appendLog("SMS inbound from $address: ${body.take(80)}")

                if (client.autoDraftEnabled) {
                    val action = AnitaCore.decideWithContext(body, address, useOnDevice = true)
                    action.reply?.let { reply ->
                        vault.storeDraftReply(inquiry.id, reply)
                        vault.appendLog("Auto-draft generated for $address")
                    }
                }
            }
        }
    }
}
```

## SmsSender — Outbound (Multipart + Delivery Tracking)

```kotlin
object SmsSender {
    private val TAG = "InsidherSmsSender"

    suspend fun sendSms(
        context: Context,
        destinationPhone: String,
        text: String
    ): Result<String> = withContext(Dispatchers.IO) {
        try {
            val smsManager = SmsManager.getDefault()
            val parts = smsManager.divideMessage(text)
            val sentIntents = parts.mapIndexed { i, _ ->
                PendingIntent.getBroadcast(
                    context, i,
                    Intent("SMS_SENT").putExtra("part", i),
                    PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
                )
            }
            val deliveryIntents = parts.mapIndexed { i, _ ->
                PendingIntent.getBroadcast(
                    context, i,
                    Intent("SMS_DELIVERED").putExtra("part", i),
                    PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
                )
            }
            smsManager.sendMultipartTextMessage(destinationPhone, null, parts, sentIntents, deliveryIntents)
            Result.success("sent_${System.currentTimeMillis()}")
        } catch (e: Exception) {
            Log.e(TAG, "Failed to send SMS to $destinationPhone", e)
            Result.failure(e)
        }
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

    private fun buildDepositUrl(token: String): String = "https://pay.insidher.app/deposit/$token"
}
```

## Deposit Tracking (SmsModels.kt)

```kotlin
data class SmsMessage(
    val id: String = UUID.randomUUID().toString(),
    val clientId: String,           // FK to Client — NEVER null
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
    fun withMessage(message: SmsMessage): SmsConversation = copy(
        messages = messages + message,
        unreadCount = if (message.direction == Direction.INBOUND) unreadCount + 1 else unreadCount,
        lastActivity = message.timestamp
    )
    fun markRead(): SmsConversation = copy(unreadCount = 0)
}
```

## SmsRepository — Per-Client Isolation

```kotlin
class SmsRepository(
    private val context: Context,
    private val vault: EncryptedVault
) {
    private val ioDispatcher = Dispatchers.IO

    suspend fun getOrCreateConversation(client: Client): SmsConversation = withContext(ioDispatcher) {
        val phone = normalizePhone(client.phoneNumber ?: client.email)
        val saved = vault.getSmsConversation(client.id)
        if (saved != null) return@withContext saved

        val nativeMessages = loadNativeMessagesForPhone(phone, client.id)
        val conversation = SmsConversation(
            clientId = client.id,
            clientName = client.name,
            clientPhone = phone,
            messages = nativeMessages,
            unreadCount = nativeMessages.count { it.direction == SmsMessage.Direction.INBOUND && it.status == SmsMessage.SmsStatus.RECEIVED }
        )
        vault.saveSmsConversation(conversation)
        conversation
    }

    suspend fun sendSms(client: Client, body: String, depositInfo: DepositInfo? = null): SmsSendResult = withContext(ioDispatcher) {
        val phone = normalizePhone(client.phoneNumber ?: client.email)
        val messageId = UUID.randomUUID().toString()
        try {
            val result = SmsSender.sendSms(context, phone, body)
            val outboundMsg = SmsMessage(
                id = messageId,
                clientId = client.id,
                direction = SmsMessage.Direction.OUTBOUND,
                body = body,
                depositInfo = depositInfo
            )
            val conversation = vault.getSmsConversation(client.id) ?: SmsConversation(client.id, client.name, phone)
            vault.saveSmsConversation(conversation.withMessage(outboundMsg))
            SmsSendResult(result.isSuccess, messageId, result.exceptionOrNull()?.message)
        } catch (e: Exception) {
            SmsSendResult(false, messageId, e.message)
        }
    }

    private fun loadNativeMessagesForPhone(phone: String, clientId: String): List<SmsMessage> {
        // Query Android SMS ContentProvider for this phone number
        // Map to SmsMessage with clientId bound
    }

    private fun normalizePhone(input: String): String {
        val digits = input.replace(Regex("[^0-9]"), "")
        return when {
            digits.startsWith("1") && digits.length == 11 -> "+$digits"
            digits.length == 10 -> "+1$digits"
            digits.startsWith("+") -> digits
            else -> "+$digits"
        }
    }
}
```

## Key Guarantees

| Guarantee | Implementation |
|-----------|----------------|
| **Zero cross-client leakage** | Every `SmsMessage` has required `clientId` FK; queries always scoped by `clientId` |
| **Inbound → AnitaCore auto-draft** | `SmsReceiver` calls `AnitaCore.decideWithContext()` if `client.autoDraftEnabled` |
| **Deposit tracking** | `SmsMessage.depositInfo` stores amount, link, confirmed status, provider reference |
| **Delivery tracking** | `PendingIntent` arrays for `SMS_SENT` / `SMS_DELIVERED` per part |
| **Multipart support** | `divideMessage()` + `sendMultipartTextMessage()` handles >160 chars |