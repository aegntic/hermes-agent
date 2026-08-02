---
name: android-production-hardening
description: Convert Android demo/simulation apps to production-ready with real implementations. Covers signed AAB build, encrypted local storage (SQLCipher + Keystore), on-device ML inference, spring physics UI, multi-file architecture, ProGuard/R8 optimization, and production asset pipeline.
version: 1.0.0
author: Hermes Apollo
license: MIT
metadata:
  hermes:
    tags: [android, kotlin, compose, sqlcipher, on-device-ml, proguard, production-ready, aab]
    related_skills: [software-development-practices, verification-before-completion, sim-to-production]
---

# Android Production Hardening

## When To Use

Use this skill when an Android demo/simulation app needs production hardening:

- **Signed AAB generation** with Gradle wrapper + keystore (no Play Store upload automation)
- **Encrypted local storage** using SQLCipher + Android Keystore for key material
- **On-device ML inference** branch (quantized models via TFLite/llama.cpp/GGUF)
- **Spring physics UI** with Compose blur RenderEffect glassmorphism
- **Multi-file architecture** split from monolithic Activity (domain/core/data/ui layers)
- **ProGuard/R8 rules** for Compose, Gson, and app-specific keeps
- **Production mipmap icons** generated from source at all densities

## Operating Rules

1. **Never ship demo stubs**: Every "simulated" path must have a real implementation or explicit fallback with logging.
2. **Gradle wrapper mandatory**: Commit `gradlew`, `gradle/wrapper/gradle-wrapper.jar`, `gradle-wrapper.properties` — no system Gradle dependency.
3. **Keystore in repo (demo) or CI secret (prod)**: For demo, generate `luxe-release.keystore` with known pass. For prod, inject via CI.
4. **SQLCipher passphrase from Keystore**: Never hardcode passphrase. Derive or use Keystore SecretKey to encrypt the passphrase itself.
5. **On-device path must load**: `OnDeviceLuxe.loadModel()` called before first inference. Stub returns structured action matching cloud schema.
6. **Blur via Compose `.blur(radius)`**: Uses RenderEffect under the hood (API 31+). No manual RenderEffect boilerplate needed.
7. **Architecture layers**: `domain/` (models), `core/` (business logic + schema), `data/` (repo/vault), `ui/components/`, `ui/screens/`, `MainActivity` delegates only.
8. **ProGuard keeps**: Compose runtime, Gson, app domain models, any reflection-used classes.

## Default Execution Loop

1. **Install SDK + Gradle wrapper**: `sdkmanager` + commit wrapper files
2. **Clean build debug**: Verify `assembleDebug` passes
3. **Add SQLCipher dependency**: `net.zetetic:android-database-sqlcipher:4.5.4@aar`
4. **Implement EncryptedVault**: Keystore key gen + open/get/store/log
5. **Extract LuxeCore + OnDeviceLuxe**: Shared decision logic + local inference stub
6. **Split UI into components/screens**: GlassCard, InquiriesScreen, LuxeScreen, ScheduleScreen
7. **Add spring blur**: `.blur(16.dp)` on GlassCard
8. **Generate mipmaps**: Python PIL resize from source icon → all densities
9. **ProGuard rules**: Create `proguard-rules.pro`, enable `minifyEnabled true` in release
10. **Build signed AAB**: `./gradlew clean bundleRelease` → verify `app-release.aab`
11. **Smoke test on emulator**: Install debug APK, launch, verify flow

## Plan Template

Create `ANDROID_HARDENING_PLAN.md`:

```markdown
# Android Production Hardening: {App Name}

## Current State
- Single Activity with inline logic: {MainActivity.kt lines}
- No local encryption: {in-memory / SharedPrefs / plaintext}
- No on-device ML: {cloud-only / mocked}
- No ProGuard: {Material3 default / no theme}
- No mipmaps: {ic_launcher only}
- No wrapper: {system Gradle required}

## Phases

### Phase 1: Build Infrastructure
- [ ] Android SDK (cmdline-tools + platform-34 + build-tools-34)
- [ ] Gradle wrapper 8.7 committed
- [ ] Keystore generated + release signingConfig
- [ ] `assembleDebug` passes
- [ ] `bundleRelease` produces signed AAB

### Phase 2: Encrypted Storage
- [ ] SQLCipher dependency added
- [ ] EncryptedVault with Keystore-backed passphrase
- [ ] Tables: inquiries, audit_logs
- [ ] Store/getAll/appendLog verified in UI

### Phase 3: On-Device Inference
- [ ] LuxeCore.decide() extracted (shared logic)
- [ ] OnDeviceLuxe.infer() stub with same signature
- [ ] Toggle in UI (cloud vs on-device)
- [ ] Both paths return LuxeAction with valid JSON schema

### Phase 4: Architecture Split
- [ ] domain/LuxeAction.kt, Inquiry.kt
- [ ] core/LuxeCore.kt, LuxeSchema.kt
- [ ] data/EncryptedVault.kt
- [ ] ui/components/GlassCard.kt (blur)
- [ ] ui/screens/*.kt
- [ ] MainActivity delegates to LuxeThresholdApp

### Phase 5: Polish + Ship
- [ ] GlassCard uses `.blur(16.dp)`
- [ ] ProGuard rules for Compose/Gson/domain
- [ ] Mipmaps mdpi/hdpi/xhdpi/xxhdpi/xxxhdpi
- [ ] Theme: obsidian bg, pearl accent, no action bar
- [ ] `bundleRelease` → 20-30MB AAB
- [ ] Emulator smoke test: install → launch → process 4 inquiries → verify log encryption

## Verification Checklist

- [ ] `./gradlew clean assembleDebug` → BUILD SUCCESSFUL
- [ ] `./gradlew clean bundleRelease` → BUILD SUCCESSFUL + signed AAB
- [ ] AAB size reasonable (20-30MB for Compose app)
- [ ] `adb install debug.apk` → launches
- [ ] Process inquiry → LuxeAction logged to SQLCipher DB
- [ ] Toggle on-device → same action shape, logged "(on-device)"
- [ ] Audit log persists across app restart (encrypted)
- [ ] No ProGuard crashes (minifyEnabled true works)
- [ ] Mipmap icons render at all densities
- [ ] Theme colors correct (0xFF0C0C0E bg, 0xFFE8D9C0 primary)
```

## Gotchas

- **SQLCipher `getWritableDatabase(passphrase)` not `writableDatabase`**: SQLCipher's `SQLiteOpenHelper` override requires char array passphrase. Standard `getWritableDatabase()` throws "file is encrypted or not a database".
- **Keystore alias collision**: Use unique alias per app (`luxe_vault_key`). If `keyStore.containsAlias()` returns true but key unusable, delete and regenerate.
- **Compose `.blur()` requires API 31+**: Works on minSdk 26 but blur no-op on older. For production, wrap in `if (Build.VERSION.SDK_INT >= 31)` or accept graceful degradation.
- **ProGuard breaks Compose without keeps**: Must keep `androidx.compose.**`, `androidx.compose.runtime.**`, `androidx.compose.ui.**`. Also keep Gson adapters and any `@Serializable` classes.
- **Gradle wrapper JAR must be real**: Download from `gradle/gradle` release tag, not generated. Corrupt JAR = "Could not find or load main class org.gradle.wrapper.GradleWrapperMain".
- **sdkmanager licenses**: Run `yes | sdkmanager --licenses` before installing packages. Non-interactive CI needs this pre-accepted.
- **AVD x86_64 + swiftshader_indirect**: For headless CI, use `-gpu swiftshader_indirect -no-boot-anim -no-audio`. ARM images slower without KVM.
- **On-device model stub**: Return `LuxeAction` with identical schema to cloud. Real impl loads `.tflite`/.gguf via NDK or TFLite `Interpreter`. Stub must not crash.
- **JSON schema enforcement**: `LuxeCore.enforceJson()` must validate every field (action enum, confidence 0-1, handoff level enum). Reject malformed → forced handoff.
- **Multi-file split import hell**: After moving code, rebuild. Kotlin "Unresolved reference" usually means missing import or wrong package. Use IDE "Optimize Imports" or manual fix.

## Reference Files

- `references/sqlcipher-keystore-pattern.md` — Keystore-backed passphrase derivation for SQLCipher
- `references/compose-blur-rendereffect.md` — Spring blur via Compose `.blur()` and manual RenderEffect fallback
- `references/proguard-compose-gson.md` — Minimal ProGuard rules for Compose + Gson + domain models
- `references/gradle-wrapper-setup.md` — Wrapper files, JAR download, properties, verification
- `references/mipmap-generation-pil.md` — Python PIL script for all density icons from single source
- `references/on-device-inference-stub.md` — OnDeviceLuxe pattern matching cloud schema
- `references/android-emulator-headless.md` — AVD create, launch, adb install, screencap workflow

## E2E Audit Commands

```bash
# Build
./gradlew clean assembleDebug --no-daemon
./gradlew clean bundleRelease --no-daemon

# Verify AAB
ls -lh app/build/outputs/bundle/release/app-release.aab

# Emulator smoke test
sdkmanager "emulator" "system-images;android-34-ext10;google_apis_playstore;x86_64"
avdmanager create avd -n test -k "system-images;android-34-ext10;google_apis_playstore;x86_64" --device pixel --force
emulator -avd test -no-snapshot-load -gpu swiftshader_indirect -no-boot-anim -no-audio &
adb wait-for-device shell getprop sys.boot_completed
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.thresholdinc.luxe/.MainActivity
adb shell screencap -p /sdcard/preview.png && adb pull /sdcard/preview.png preview.png

# Verify SQLCipher encryption
adb shell run-as com.thresholdinc.luxe cat databases/luxe_vault.db | xxd | head -20
# Should show encrypted garbage, not plaintext SQL
```