# Insidher Liquid Glass Neumorphism UI (2026-07-09 Session)

## Visual Direction
- Deep obsidian background (#0A0A0A) with warm marble veining + fine stone grain.
- Amber-gold ambient lighting (top-left + bottom-right).
- Cards/tiles: **raised** above surface — strong layered drop shadows, inner liquid thickness, specular top-left highlight.
- Buttons/toggles/inlays: **etched/sunk** by default (inset shadows, lower elevation).
- Clickable elements: subtle 11.11° isometric tilt.

## Hydraulic Interaction Language (Mandatory for Buttons)
1. Default = Raised (floating, clear shadow).
2. On press = Quick etch/sink (60-80ms).
3. On release = Slow hydraulic rise (~1100-1200ms) with damped easing. Never instant snap.
- Feels like high-end audio equipment volume knob.

## Core Components
- `InsidherCard`: raised liquid glass. Use shadow(18.dp) + drawBehind for inner glow + specular linearGradient.
- `InsidherButton(isPrimary: Boolean)`: 
  - Primary: warm gold fill.
  - Ghost: etched glass.
  - Implements hydraulic via Animatable(sink), LaunchedEffect(isPressed) with tween(70, FastOutSlowIn) sink / tween(1150, LinearOutSlowIn) rise.
  - graphicsLayer { translationY = sink; rotationX = tilt*0.65f; rotationY = -tilt*0.35f; cameraDistance }
  - drawBehind conditional for inset (reversed gradient when pressed) vs specular.
  - pointerInput for press state + separate clickable.
- `InsidherBackground`: Canvas with obsidian fill + linearGradient washes for lighting + cubicTo Path veins (low alpha) + sparse dots for grain.

## Depth System
- Raised: positive elevation, outer dark shadow (bottom-right), specular top-left.
- Etched: inset (reversed lighting), darker base.
- Hierarchy: raised cards above marble; etched elements inside card plane.

## Implementation Notes
- Use Animatable + rememberCoroutineScope for precise control (not Material indication).
- 11.11° tilt only on press for isometric feel on mobile.
- Theme tokens: InsidherTokens.Obsidian, AmberGold (#C5A26F), Specular, Etched, RaisedGlass, InnerGlow.
- Apply to all interactive: replace Material Button/Card, update TextField containers to etched.
- Marble simulation (no assets): Canvas drawRect gradients + drawPath + drawCircle.
- Keep comments in code explaining depth + hydraulic logic.

## Build/Test
After UI changes:
./gradlew assembleDebug
adb install -r ...
adb shell am start -n com.thresholdinc.luxe/.MainActivity
adb shell screencap -p /sdcard/insidher-style.png && adb pull ...

## Pitfalls
- Missing `import androidx.compose.ui.geometry.Offset` for drawBehind start/end → Unresolved reference.
- Unused vars (e.g. contentColor, ctx) produce warnings; clean before claiming clean build.
- pointerInput while(true) awaitPointerEvent can race with clickable; keep onClick separate and test release trigger.
- Tilt + sink on graphicsLayer requires density for cameraDistance.
- Ensure no emdash in comments or strings.

See main SKILL.md for workflow integration. Add when extending to more screens or adding spring physics on top of neumorph.
