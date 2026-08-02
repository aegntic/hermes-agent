# Mipmap Icon Generation (Python PIL)

## One-Liner from Source

```bash
python3 -c "
from PIL import Image
src = Image.open('assets/icon.png').convert('RGBA')
sizes = {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
for dpi, size in sizes.items():
    img = src.resize((size, size), Image.Resampling.LANCZOS)
    img.save(f'app/src/main/res/mipmap-{dpi}/ic_launcher.png', 'PNG')
    # Round variant
    mask = Image.new('L', (size, size), 0)
    from PIL import ImageDraw
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, size, size], radius=size//6, fill=255)
    round_img = Image.new('RGBA', (size, size), (0,0,0,0))
    round_img.paste(img, mask=mask)
    round_img.save(f'app/src/main/res/mipmap-{dpi}/ic_launcher_round.png', 'PNG')
print('All mipmaps generated')
"
```

## Densities & Sizes

| Density | Multiplier | Launcher Size | Round Size |
|---------|------------|---------------|------------|
| mdpi    | 1.0x       | 48x48         | 48x48      |
| hdpi    | 1.5x       | 72x72         | 72x72      |
| xhdpi   | 2.0x       | 96x96         | 96x96      |
| xxhdpi  | 3.0x       | 144x144       | 144x144    |
| xxxhdpi | 4.0x       | 192x192       | 192x192    |

## Source Requirements

- Source icon: **512x512** minimum (for xxxhdpi 192 with headroom)
- Format: PNG with alpha channel
- Background: Transparent or solid brand color
- No padding — icon should fill canvas

## In Manifest

```xml
<application
    android:icon="@mipmap/ic_launcher"
    android:roundIcon="@mipmap/ic_launcher_round"
    ... >
```

## Verification

```bash
# Check all densities exist
ls app/src/main/res/mipmap-*/ic_launcher.png
ls app/src/main/res/mipmap-*/ic_launcher_round.png

# Verify sizes
file app/src/main/res/mipmap-*/ic_launcher.png

# Build and verify in APK
./gradlew assembleDebug
aapt dump badging app/build/outputs/apk/debug/app-debug.apk | grep icon
```

## For Luxe Threshold

Source: `assets/icon.png` (FLUX-generated, 512x512, obsidian bg with pearl accent)
Output: 10 files across 5 densities (regular + round)
Theme colors: `#0C0C0E` background, `#E8D9C0` pearl accent