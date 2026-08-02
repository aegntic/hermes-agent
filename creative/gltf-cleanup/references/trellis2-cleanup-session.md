# Session Reference: TRELLIS.2 Output Cleanup

## Original Model
- **Source**: `microsoft/TRELLIS.2` (Hugging Face Space)
- **File**: `sample_2026-07-26T184846.952.glb`
- **Size**: 16.8 MB (17M on disk)

## Assimp Info (Before)
```
Nodes:              2
Meshes:             2 (geometry_0 x2 - line + triangle)
Vertices:           286,780
Faces:              296,232
Materials:          1 (with 11 PBR properties)
Textures (embed.):  0
Animations:         0
Primitive Types:    line, triangle
Bounds:             ~1×1×0.6 units, centered
```

## Blender Import (Before)
- Vertices: 276,021
- Faces: 296,232
- Materials: 2 (duplicate "material")

## Cleanup Applied
1. **Merge by distance** (0.0001): 276,021 → 142,157 verts
2. **Sharp edge marking**: boundary edges + interior >30°
3. **Edge Split modifier**: 30° split angle
4. **Decimate (ratio 0.4)**: 142k → ~188k verts (post-edge-split adds verts)
5. **Single material consolidation**
6. **Normal recalculation**

## Result (After)
- **File**: `~/cleaned_model.glb` (12 MB)
- **Vertices**: 187,991
- **Faces**: 118,122
- **Materials**: 1
- **Size reduction**: ~30%

## Command Used
```bash
blender --background --python /tmp/cleanup_glb_v2.py
```

## Notes
- The original had two primitives in one mesh: wireframe (line) + surface (triangle)
- Blender imports both as single mesh; remove_doubles handles the wireframe vertices
- Draco compression unavailable (lib not installed) — file larger than it could be
- For sharper corners: lower SHARP_ANGLE_DEG to 20-25
- For more aggressive decimation: try 0.2-0.3 ratio, but check for feature loss