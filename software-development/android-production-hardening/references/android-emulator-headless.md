# Android Emulator Headless Workflow (CI / Local Preview)

## Install Emulator + System Image

```bash
export ANDROID_HOME=~/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator

# Install emulator + x86_64 system image (fastest for headless)
sdkmanager "emulator" "system-images;android-34-ext10;google_apis_playstore;x86_64"

# Create AVD
avdmanager create avd -n test -k "system-images;android-34-ext10;google_apis_playstore;x86_64" --device pixel --force
```

## Launch Headless

```bash
# Background, no audio/boot anim, software GPU (works without KVM)
emulator -avd test -no-snapshot-load -gpu swiftshader_indirect -no-boot-anim -no-audio &
EMULATOR_PID=$!

# Wait for boot
adb wait-for-device shell 'while [[ -z $(getprop sys.boot_completed) ]]; do sleep 1; done'
# Or simpler:
adb wait-for-device shell getprop sys.boot_completed
```

## Install & Launch App

```bash
# Install debug APK
adb install -r app/build/outputs/apk/debug/app-debug.apk

# Launch main activity
adb shell am start -n com.thresholdinc.luxe/.MainActivity
```

## Capture Screenshot

```bash
adb shell screencap -p /sdcard/preview.png
adb pull /sdcard/preview.png preview.png
```

## Cleanup

```bash
# Kill emulator
kill $EMULATOR_PID
# Or:
adb emu kill
```

## Common Issues

| Issue | Fix |
|-------|-----|
| `emulator: command not found` | `sdkmanager "emulator"` + add `$ANDROID_HOME/emulator` to PATH |
| AVD creation fails "Package path not valid" | Run `sdkmanager --list` to find exact system image path |
| Emulator won't start (KVM) | Use `-gpu swiftshader_indirect` for software rendering |
| `adb: device offline` after boot | Wait longer, or `adb kill-server && adb start-server` |
| Screenshot fails "permission denied" | `adb shell screencap` works; pulling requires `adb pull` |
| Port 5554/5555 in use | `adb kill-server` then restart, or `lsof -ti:5554 | xargs kill -9` |

## For Luxe Threshold

```bash
# Full smoke test from project root
cd /home/ae/AE/02_Showcase/THRESHOLD-INC/luxe-agent
export ANDROID_HOME=~/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator

# Build
./gradlew clean assembleDebug --no-daemon

# Emulator
avdmanager create avd -n luxe-test -k "system-images;android-34-ext10;google_apis_playstore;x86_64" --device pixel --force
emulator -avd luxe-test -no-snapshot-load -gpu swiftshader_indirect -no-boot-anim -no-audio &
sleep 45  # or poll sys.boot_completed

# Test
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell am start -n com.thresholdinc.luxe/.MainActivity
sleep 3
adb shell screencap -p /sdcard/preview.png && adb pull /sdcard/preview.png luxe-preview.png

# Verify
ls -lh luxe-preview.png
# Should be ~300KB PNG of app running
```