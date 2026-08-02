# Visible Desktop Emulator + computer_use Verification (Linux)

User-requested pattern for observing the running app on the host desktop instead of (or in addition to) headless.

## When to use
- User explicitly says "see the app", "open it on my local linux machine", "use computer use to check its working", or "leave it open so I can test".
- Manual verification, screenshot review by human, or interactive testing is desired.

## Core steps (exact sequence that succeeded)
1. Kill any prior headless instance:
   ```bash
   adb -s emulator-5554 emu kill 2>/dev/null || pkill -f 'qemu-system.*luxe-test' || true
   ```

2. Start **visible** emulator (drop -no-window):
   ```bash
   export ANDROID_SDK_ROOT=/home/ae/android-sdk
   $ANDROID_SDK_ROOT/emulator/emulator -avd luxe-test -gpu swiftshader_indirect -memory 2048 &
   ```

3. Wait for device + boot:
   ```bash
   adb wait-for-device
   # poll sys.boot_completed with timeout loop
   ```

4. Install + launch:
   ```bash
   adb install -r app/build/outputs/apk/debug/app-debug.apk
   adb shell am start -n com.thresholdinc.luxe/.MainActivity
   ```

5. Activate window on desktop:
   ```bash
   wmctrl -a "Android Emulator - luxe-test:5554" || wmctrl -a "Emulator"
   ```

6. Verify with computer_use (key signal):
   ```bash
   computer_use(action="capture", mode="som")
   # Success: detects element with label "Android Emulator - luxe-test:5554"
   # Even when app= specific names failed and list_apps showed mostly processes.
   # Example output: window title detected at 411x731 (VM scaling)
   ```
   Plain `computer_use(action="capture", mode="som")` (no app=) worked best for detection.

7. App UI content (more reliable than host capture for inside-app):
   ```bash
   adb exec-out screencap -p > /tmp/insidher-app-open.png
   ```

8. Desktop context (optional):
   ```bash
   scrot /tmp/insidher-desktop.png
   ```

9. **Leave running**. Do not background-kill. User will interact directly on the visible window.

## Notes / pitfalls
- computer_use list_apps / capture by exact app name may not always match the emulator window (it lists kernel/processes heavily; X11 title detection via plain capture is more reliable).
- SOM elements inside the emulator window are usually just the outer frame ("window 'Android Emulator - luxe-test:5554'"); use adb for inside-app state (dumpsys activity, exec-out screencap).
- Re-activate with wmctrl if window is buried.
- Previous headless sessions leave the qemu process; always clean first when user wants visible.
- GPU: swiftshader_indirect works for both visible and headless.
- User may paste background process logs from headless starts (with -no-window); use them only for diagnosis, then switch to visible.
- Always confirm with `adb shell dumpsys activity | grep topResumedActivity` that the correct MainActivity is top.

## Related
- Primary workflow still documents headless for automated/CI cases.
- Combine with adb logcat / dumpsys activity for deeper checks.
- Screenshots saved under /tmp/ for user review.
- After verification, user may request "save where its at for now" + git commit/push of the current sources.

## Session Execution (2026-07)
- User: "i want to see the app on my local linux machine open it successfully with an emulator - computer use to check its working leave it open so i can test"
- Sequence above was followed exactly.
- computer_use successfully reported: window label "Android Emulator - luxe-test:5554"
- App confirmed topResumed via adb.
- Emulator left running visibly.