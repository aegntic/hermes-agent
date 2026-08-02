# Insidher Rebrand Session Reference

## Session Summary
Rebranded **Luxe Threshold** → **Insidher** with in-app agent **Anita Simpson** and client list area **Who Remembers**.

## Changes Made

### 1. SplashScreen.kt
- "L U X E" → "I N S I D H E R"
- "THRESHOLD GUARDIAN" → "ANITA SIMPSON"

### 2. OnboardingScreen.kt
- Header: "L U X E" → "I N S I D H E R"
- Step 1: "PROFESSIONAL SOVEREIGNTY" → "WHO REMEMBERS" (Anita remembers client preferences)
- Step 2: "ENCRYPTED AUDIT VAULT" → "ENCRYPTED MEMORY VAULT" (client data + conversations)
- Step 3: "SECURE COORDINATION" → "SOVEREIGN COORDINATION" (Anita escalates only when needed)

### 3. LuxeThresholdApp.kt (MainApp)
- TopAppBar title: "Luxe Threshold" → "Insidher"
- Bottom nav tab 0: "Inquiries" → "Who Remembers"
- Bottom nav tab 1: "Luxe" → "Anita"
- Log output: "Luxe: ..." → "Insidher: ..."

### 4. InquiriesScreen.kt
- Header: "Active Inquiries" → "Who Remembers"
- Button: "Process with Luxe" → "Ask Anita"

### 5. LuxeScreen.kt → AnitaScreen.kt
- Function renamed: `LuxeScreen` → `AnitaScreen`
- Title: "Luxe AI • Guardian Mode" → "Anita Simpson • Memory Mode"
- Subtitle: "Private endpoint or on-device quantized..." → "On-device encrypted vault • JSON schema enforced • SQLCipher + Keystore"
- Card text: Replaced LuxeCore.LUXE_PROMPT with "Anita remembers every client preference, conversation, and detail. Sovereign memory — only you hold the keys."

### 6. strings.xml
- app_name: "Luxe Threshold" → "Insidher"
- luxe_tagline: "Precision coordination for independent professionals" → "Anita Simpson remembers so you don't have to"
- inquiries: "Inquiries" → "Who Remembers"
- luxe: "Luxe" → "Anita"

### 7. Logging (SplashScreen.kt)
- Added debug Log.d/Log.e tags: "LuxeSplash"
- Wrapped vault.getConfig in try/catch
- Added 3-second fallback delay to force navigation if DB hangs

## Build & Test Commands
```bash
cd /home/ae/AE/02_Showcase/THRESHOLD-INC/luxe-agent
./gradlew assembleDebug
/home/ae/android-sdk/platform-tools/adb install -r app/build/outputs/apk/debug/app-debug.apk
/home/ae/android-sdk/platform-tools/adb shell am start -n com.thresholdinc.luxe/.MainActivity
/home/ae/android-sdk/platform-tools/adb exec-out screencap -p > /tmp/insidher.png
```

## Screenshots Captured
- `/tmp/insidher.png` — Onboarding screen
- `/tmp/insidher-onboard.png` — Onboarding step 1 (WHO REMEMBERS)

## Package Name
**Unchanged**: `com.thresholdinc.luxe` (only UI strings rebranded)

## Key Lesson: Splash Hang Fix
SQLCipher first-open native lib load + Keystore key gen blocks `getWritableDatabase()` in `LaunchedEffect`. Always:
1. Wrap in try/catch/catch
2. Add 3-second fallback `delay(3000)` with second check
3. Log with unique tag for `adb logcat | grep TagName` filtering