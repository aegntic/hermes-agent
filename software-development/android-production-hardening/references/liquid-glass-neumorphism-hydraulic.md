# Liquid Glass Neumorphism + Hydraulic Interactions (Insidher Premium Style)

## Visual System
- Background: deep obsidian `#0A0A0A` with warm marble veining (subtle cubic Path strokes low alpha) + fine grain (sparse dots) + amber-gold ambient lighting (two low-alpha linear gradients: top-left and bottom-right).
- Hierarchy: raised elements (cards) float with strong layered drop shadows + specular top-left highlight + inner liquid thickness/glow.
- Etched/sunk elements (buttons default, inlays): inset via reversed gradients/shadows, lower elevation.
- Interactive tilt: subtle 11.11° isometric on press/hover where appropriate (graphicsLayer rotationX/Y + cameraDistance).
- Feel: thick, physical, expensive — like high-end audio gear. Calm, deliberate, premium.

## Hydraulic Interaction Language (mandatory for all clickable)
1. Default state = Raised (clear shadow, specular).
2. On press = Quickly etches/sinks (fast 60-80ms, e.g. 70ms tween with FastOutSlowInEasing).
3. On release = Slow hydraulic rise back to raised (~1100-1200ms, e.g. 1150ms with LinearOutSlowInEasing damped). Never snap or instant return.
- Implementation: `Animatable<Float>` for sink depth (0=raised, + = sunk depth in px for translationY).
- Trigger: `pointerInput` + `awaitPointerEventScope` or `detectTapGestures(onPress = { isPressed=true; tryAwaitRelease(); isPressed=false })`.
- Combine with `LaunchedEffect(isPressed) { if (pressed) sink.animateTo(9f, tween(70)) else sink.animateTo(0f, tween(1150)) }`.
- Apply: `graphicsLayer { translationY = sink.value; rotationX = if(pressed) 11.11f * 0.65f else 0f; rotationY = -tilt * 0.35f; cameraDistance = 12f * density }`.
- Visual: `shadow(elevation = if(pressed) 2.dp else 10.dp)`, `drawBehind` for specular (raised) or inset dark gradient (etched/sunk).
- No default ripple: `indication = null`.

## Core Components
- **InsidherCard**: raised liquid glass.
  - `shadow(18.dp, ambientColor=Black(0.55f), spot=Black(0.45f))`
  - `background(RaisedGlass)`
  - `drawBehind`: vertical inner glow gradient + linear specular top-left.
  - Rounded 14.dp, padding 16.dp.
- **InsidherButton**(onClick, isPrimary=true/false):
  - Primary: AmberGold fill, dark content, raised specular.
  - Ghost: Etched dark, warm text, inset by default.
  - Full hydraulic + tilt as above.
- **InsidherBackground**: wrapper Box(obsidian) + Canvas for all marble/vein/ambient/grain layers. Use for root containers and main content areas.

## Implementation Patterns (Compose)
```kotlin
val sink = remember { Animatable(0f) }
var isPressed by remember { mutableStateOf(false) }

LaunchedEffect(isPressed) {
  sink.animateTo(
    targetValue = if (isPressed) 9f else 0f,
    animationSpec = if (isPressed) tween(70, easing = FastOutSlowInEasing) 
                    else tween(1150, easing = LinearOutSlowInEasing)
  )
}

Box(
  modifier = Modifier
    .graphicsLayer { ... tilt + translationY = sink.value }
    .shadow(...)
    .background(...)
    .drawBehind { if (isPressed || !primary) insetGradient else specularGradient }
    .pointerInput(...) { ... set isPressed }
    .clickable(onClick = onClick, indication = null, ...)
) { content }
```
- Colors (tokens): Obsidian=0xFF0A0A0A, AmberGold=0xFFC5A26F, Specular=0xFFE8D9C0, RaisedGlass=0xFF1C1B18, Etched=0xFF0F0E0C, TextPrimary warm light.
- Canvas veins: Path.moveTo + cubicTo for organic marble; low alpha 0.03-0.06f; fine grain via small circles.
- Hierarchy strict: cards raised above bg; etched buttons sit inside/lower than card plane.

## When to Apply
- Replace prior blur glassmorphism / spring UI with this depth + hydraulic system for premium feel.
- All interactive surfaces in Insidher (Who Remembers, Anita, Schedule, settings actions).
- Root Scaffold/boxes wrapped in InsidherBackground.
- Theme: obsidian bg, no flat Material surfaces for core components.

## Pitfalls
- Animatable must be `remember { Animatable(0f) }`; LaunchedEffect on isPressed for timing separation.
- Tilt values: keep subtle (0.65x factor); full 11.11° distorts small buttons.
- Order in modifier chain: graphicsLayer + shadow before background/drawBehind.
- Emulator vs device: hydraulic rise feels slower/more mechanical on real hardware; test timings.
- Performance: Canvas in background OK for static; avoid heavy paths in lists.
- No Material Button/Card for styled ones; custom Box + modifiers for control.
- CameraDistance on graphicsLayer for believable perspective (8-12 * density).

## Verification
- Visual: cards clearly float with shadow + specular; buttons sink on press (quick), rise slowly on release.
- Interaction: 70ms down, 1150ms up feel deliberate/expensive (no snap).
- Tilt visible on press for interactive.
- Marble bg present with veins + dual amber washes.
- No em-dashes, follow ponytail output when coding updates.
- Emulator: `./gradlew assembleDebug`, adb install -r, am start, screencap for before/after.
- Hierarchy: raised > etched maintained in all screens.

## Related Updates
- Update InsidherCard/InsidherButton in ui/components/.
- Swap GlassCard usages or alias.
- Theme tokens + bg in LuxeThresholdApp and screens.
- Apply to InquiriesScreen (clients/inquiries), AnitaScreen, ScheduleScreen.
