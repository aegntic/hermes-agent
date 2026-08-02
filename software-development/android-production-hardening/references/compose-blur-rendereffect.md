# Compose Blur / RenderEffect Spring Glassmorphism

## Compose `.blur()` (API 31+, recommended)

```kotlin
@Composable
fun GlassCard(modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    Box(
        modifier = modifier
            .background(Color(0xFF1A1A1F).copy(0.9f), RoundedCornerShape(16.dp))
            .border(1.dp, Color(0xFFE8D9C0).copy(0.2f), RoundedCornerShape(16.dp))
            .blur(16.dp)  // RenderEffect.createBlurEffect under the hood
            .padding(16.dp)
    ) { content() }
}
```

- Uses `RenderEffect.createBlurEffect(radiusX, radiusY, TileMode.CLAMP)` internally
- Hardware accelerated on supported devices
- No-op on API < 31 (graceful degradation)
- Spring feel comes from blur radius + animation if needed

## Manual RenderEffect (for custom spring physics)

```kotlin
@Composable
fun SpringGlassCard(
    modifier: Modifier = Modifier,
    blurRadius: Float = 16f,
    content: @Composable () -> Unit
) {
    val springPosition by remember { mutableStateOf(0f) }
    // Animate blur radius with spring
    val animatedRadius by animateFloatAsState(
        targetValue = blurRadius + springPosition,
        animationSpec = spring(dampingRatio = Spring.DampingRatioMediumBouncy, stiffness = Spring.StiffnessLow)
    )

    Box(
        modifier = modifier
            .background(Color(0xFF1A1A1F).copy(0.9f), RoundedCornerShape(16.dp))
            .border(1.dp, Color(0xFFE8D9C0).copy(0.2f), RoundedCornerShape(16.dp))
            .graphicsLayer {
                if (Build.VERSION.SDK_INT >= 31) {
                    renderEffect = RenderEffect.createBlurEffect(
                        animatedRadius, animatedRadius, Shader.TileMode.CLAMP
                    )
                }
            }
            .padding(16.dp)
    ) { content() }
}
```

## Usage Notes

- `.blur(radius)` is the simple path — use it unless you need animated spring radius
- For animated spring blur: `graphicsLayer { renderEffect = ... }` + `animateFloatAsState` with `spring()` spec
- `Shader.TileMode.CLAMP` prevents edge artifacts
- Combine with `background()` + `border()` for full glassmorphism
- Color: obsidian `0xFF0C0C0E` bg, surface `0xFF1A1A1F`, pearl accent `0xFFE8D9C0`

## Performance

- Blur is GPU-accelerated via RenderEffect
- Large radius (> 30) may drop frames on low-end — cap at 20-24 for UI cards
- Don't blur full-screen backgrounds — blur the card, not the backdrop
- Test on API 31+ emulator and physical device