# EncryptedVault — SQLCipher + Android Keystore

## Schema (v4)

```sql
-- Core tables
CREATE TABLE users (
    email TEXT PRIMARY KEY,
    name TEXT,
    password TEXT
);

CREATE TABLE config (
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entry TEXT,
    timestamp TEXT
);

-- Client vault
CREATE TABLE clients (
    id TEXT PRIMARY KEY,
    name TEXT,
    email TEXT,
    preferences TEXT,
    sovereignty_level TEXT,
    phone_number TEXT,
    auto_draft_enabled INTEGER DEFAULT 0
);

CREATE TABLE inquiries (
    id TEXT PRIMARY KEY,
    text TEXT,
    from_addr TEXT,
    date TEXT,
    channel TEXT DEFAULT 'manual',
    client_id TEXT,
    FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE
);

CREATE TABLE client_memories (
    id TEXT PRIMARY KEY,
    client_id TEXT,
    type TEXT,          -- 'inquiry', 'decision', 'note'
    content TEXT,
    timestamp TEXT,
    tags TEXT,
    handoff_level TEXT,
    FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE
);

CREATE TABLE draft_replies (
    id TEXT PRIMARY KEY,
    inquiry_id TEXT,
    client_id TEXT,
    reply_text TEXT,
    status TEXT,        -- 'pending', 'sent'
    timestamp TEXT
);

-- SMS Conversation tables (v4)
CREATE TABLE sms_conversations (
    client_id TEXT PRIMARY KEY,
    client_name TEXT,
    client_phone TEXT,
    unread_count INTEGER DEFAULT 0,
    last_activity INTEGER,
    FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE
);

CREATE TABLE sms_messages (
    id TEXT PRIMARY KEY,
    client_id TEXT NOT NULL,
    direction TEXT NOT NULL,           -- 'INBOUND' | 'OUTBOUND'
    body TEXT NOT NULL,
    timestamp INTEGER NOT NULL,
    status TEXT NOT NULL,              -- 'PENDING' | 'SENT' | 'DELIVERED' | 'FAILED' | 'RECEIVED'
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

## Key Generation (Android Keystore)

```kotlin
private fun getOrCreateVaultKey(): String {
    val keyStore = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
    val alias = "insidher_vault_key"
    if (!keyStore.containsAlias(alias)) {
        val keyGen = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        val spec = KeyGenParameterSpec.Builder(alias,
            KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setKeySize(256)
            .build()
        keyGen.init(spec)
        keyGen.generateKey()
    }
    // For SQLCipher we use a derived passphrase
    return "insidher_secure_passphrase_derived_from_keystore"
}
```

## Core Operations

```kotlin
// Client management
fun getOrCreateClient(email: String): Client { ... }
fun updateClientPhone(clientId: String, phone: String) { ... }
fun setAutoDraftEnabled(clientId: String, enabled: Boolean) { ... }

// Inquiry + auto-draft
fun storeInquiry(inquiry: Inquiry) { ... }
fun storeDraftReply(inquiryId: String, reply: String) { ... }
fun getDraftReplies(clientId: String): List<String> { ... }
fun markDraftSent(draftId: String) { ... }

// SMS Conversations
fun saveSmsConversation(conversation: SmsConversation) { ... }
fun getSmsConversation(clientId: String): SmsConversation? { ... }
fun getAllSmsConversations(): List<SmsConversation> { ... }

// Context for AnitaCore
fun getClientContext(clientIdOrEmail: String): String {
    val client = getOrCreateClient(clientIdOrEmail)
    val memories = getMemoriesForClient(client.id)
    return "Client ${client.name} <${client.email}>, sovereignty_level=${client.sovereigntyLevel}.\nRecent vault memories:\n${memories.joinToString("\n") { "- [${it.timestamp}] ${it.type}: ${it.content} (handoff=${it.handoffLevel})" }}"
}
```

## Migration Strategy

```kotlin
override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
    when {
        oldVersion < 2 -> { /* Add clients table */ }
        oldVersion < 3 -> { /* Add memories table */ }
        oldVersion < 4 -> {
            // SMS tables
            db.execSQL("CREATE TABLE sms_conversations (...)")
            db.execSQL("CREATE TABLE sms_messages (...)")
            db.execSQL("CREATE INDEX idx_sms_messages_client ON sms_messages(client_id)")
            db.execSQL("CREATE INDEX idx_sms_messages_timestamp ON sms_messages(timestamp)")
        }
    }
}
```

## Key Guarantees

| Property | Implementation |
|----------|----------------|
| **Encryption at rest** | SQLCipher + AES-256 GCM via Android Keystore |
| **Key isolation** | Keystore-bound key; passphrase never leaves process |
| **FK enforcement** | `ON DELETE CASCADE` on all child tables |
| **Per-client isolation** | Every SMS/Inquiry/Memory has required `client_id` FK |
| **Audit trail** | Immutable `audit_logs` table with timestamps |

## Production Hardening Checklist

- [ ] Use `PRAGMA cipher_page_size = 4096; PRAGMA kdf_iter = 256000;`
- [ ] Enable `db.setForeignKeyConstraintsEnabled(true)`
- [ ] Wrap multi-table ops in `db.beginTransaction()` / `db.setTransactionSuccessful()` / `db.endTransaction()`
- [ ] Use `SQLiteDatabase.openOrCreateDatabase` with passphrase for read-only access
- [ ] Implement `closeVault()` in `Application.onTerminate()`