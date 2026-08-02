# SQLCipher + Android Keystore Pattern

## The Problem

SQLCipher requires a passphrase to open the encrypted database. Hardcoding it defeats the purpose. Android Keystore can generate/hold a `SecretKey` (AES-256 GCM) that we use to encrypt/decrypt the SQLCipher passphrase itself — so the passphrase is never in plaintext in code or prefs.

## Implementation

```kotlin
// 1. Get or create a Keystore SecretKey for this app
private fun getOrCreateVaultKey(): SecretKey {
    val keyStore = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
    val alias = "luxe_vault_key"
    if (!keyStore.containsAlias(alias)) {
        val keyGen = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        val spec = KeyGenParameterSpec.Builder(alias,
            KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setKeySize(256)
            .setUserAuthenticationRequired(false) // or true for biometric
            .build()
        keyGen.init(spec)
        keyGen.generateKey()
    }
    return keyStore.getEntry(alias, null) as KeyStore.SecretKeyEntry).secretKey
}

// 2. Encrypt the SQLCipher passphrase with this key
private fun encryptPassphrase(plain: String): ByteArray {
    val key = getOrCreateVaultKey()
    val cipher = Cipher.getInstance("AES/GCM/NoPadding")
    val iv = ByteArray(12) { (Math.random() * 255).toByte() } // GCM needs 12-byte IV
    cipher.init(Cipher.ENCRYPT_MODE, key, GCMParameterSpec(128, iv))
    val encrypted = cipher.doFinal(plain.toByteArray())
    return iv + encrypted // prepend IV for decryption
}

// 3. Decrypt when opening DB
private fun decryptPassphrase(encrypted: ByteArray): String {
    val key = getOrCreateVaultKey()
    val cipher = Cipher.getInstance("AES/GCM/NoPadding")
    val iv = encrypted.copyOfRange(0, 12)
    val data = encrypted.copyOfRange(12, encrypted.size)
    cipher.init(Cipher.DECRYPT_MODE, key, GCMParameterSpec(128, iv))
    return String(cipher.doFinal(data))
}

// 4. Persist encrypted passphrase in SharedPreferences (or generate deterministic from key)
private const val PREFS_VAULT = "luxe_vault_prefs"
private const val KEY_ENCRYPTED_PASSPHRASE = "enc_passphrase"

fun getOrCreateVaultPassphrase(context: Context): String {
    val prefs = context.getSharedPreferences(PREFS_VAULT, Context.MODE_PRIVATE)
    val stored = prefs.getString(KEY_ENCRYPTED_PASSPHRASE, null)
    return if (stored != null) {
        decryptPassphrase(Base64.decode(stored, Base64.DEFAULT))
    } else {
        val newPass = SecureRandom().bytes(32).let { Base64.encodeToString(it, Base64.NO_WRAP) }
        val encrypted = encryptPassphrase(newPass)
        prefs.edit().putString(KEY_ENCRYPTED_PASSPHRASE, Base64.encodeToString(encrypted, Base64.DEFAULT)).apply()
        newPass
    }
}
```

## Opening SQLCipher DB

```kotlin
class EncryptedVault(ctx: Context) : SQLiteOpenHelper(ctx, "luxe_vault.db", null, 1) {
    init { SQLiteDatabase.loadLibs(ctx) }

    private fun openEncrypted(): SQLiteDatabase {
        val passphrase = getOrCreateVaultPassphrase(context).toCharArray()
        return writableDatabase(passphrase) // SQLCipher override
    }

    override fun onCreate(db: SQLiteDatabase) { ... }
    override fun onUpgrade(db: SQLiteDatabase, old: Int, new: Int) { ... }
}
```

## Verification

```bash
# Pull DB and verify it's encrypted (not plaintext SQL)
adb shell run-as com.thresholdinc.luxe cat databases/luxe_vault.db | xxd | head -20
# Should show random bytes, not "CREATE TABLE" or plaintext
```

## Gotchas

- `writableDatabase(passphrase)` not `getWritableDatabase()` — SQLCipher overloads
- `SQLiteDatabase.loadLibs(context)` MUST be called before any DB access
- Keystore entry persists across app updates; deleting app data clears it (and encrypted prefs) — DB becomes unrecoverable (by design)
- If passphrase lost, DB is bricked. For production, consider cloud backup of encrypted passphrase with user auth.