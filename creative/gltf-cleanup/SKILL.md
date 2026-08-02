---
name: gltf-cleanup
description: Clean, decimate, and sharpen GLB/GLTF 3D models using Blender Python API and assimp. Removes duplicate vertices, marks sharp edges, applies edge-split for clean corners, decimates while preserving features, recalculates normals, and consolidates materials.
tags: [3d, glb, gltf, blender, mesh-cleanup, decimation, modeling]
version: 1.0.0
---

# GLTF/GLB Mesh Cleanup & Refinement

Pipeline for turning noisy AI-generated or scanned meshes into clean, sharp-cornered assets ready for production.

## When to Use

- Model loads in Blender but looks noisy/soft
- Too many vertices/faces for target platform
- Corners are rounded that should be sharp
- Duplicate vertices from export artifacts
- Multiple materials where one should suffice
- Need to verify mesh integrity before use

## Quick Start

```bash
# 1. Inspect the model
assimp info model.glb

# 2. Run cleanup (adjust decimate ratio as needed)
blender --background --python cleanup_glb.py

# 3. Verify result
assimp info cleaned.glb
```

## Core Cleanup Script (`scripts/cleanup_glb.py`)

```python
import bpy
import bmesh

# --- Config ---
INPUT_PATH = "/path/to/model.glb"
OUTPUT_PATH = "/path/to/cleaned.glb"
DECIMATE_RATIO = 0.4      # 0.1-1.0, lower = fewer faces
SHARP_ANGLE_DEG = 30      # edges above this become sharp
MERGE_DIST = 0.0001       # duplicate vertex threshold
# ----------------

def main():
    # Clear scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()

    # Import
    bpy.ops.import_scene.gltf(filepath=INPUT_PATH)

    # Find main mesh (skip default Cube)
    main_obj = next((o for o in bpy.data.objects 
                     if o.type == 'MESH' and o.name != 'Cube'), None)
    if not main_obj:
        raise RuntimeError("No mesh found")

    bpy.context.view_layer.objects.active = main_obj
    main_obj.select_set(True)

    # 1. Merge duplicate vertices
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(main_obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=MERGE_DIST)
    bmesh.update_edit_mesh(main_obj.data)
    bpy.ops.object.mode_set(mode='OBJECT')

    # 2. Mark sharp edges (boundary + high-angle)
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(main_obj.data)
    bm.edges.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces) == 1:
            e.smooth = False  # boundary
        elif len(e.link_faces) == 2:
            try:
                if e.calc_face_angle() > SHARP_ANGLE_DEG * 3.14159 / 180:
                    e.smooth = False
            except:
                pass
    bmesh.update_edit_mesh(main_obj.data)
    bpy.ops.object.mode_set(mode='OBJECT')

    # 3. Edge Split modifier for hard corners
    mod = main_obj.modifiers.new(name="EdgeSplit", type='EDGE_SPLIT')
    mod.split_angle = SHARP_ANGLE_DEG * 3.14159 / 180
    mod.use_edge_angle = True
    mod.use_edge_sharp = True

    # 4. Decimate with feature preservation
    dec = main_obj.modifiers.new(name="Decimate", type='DECIMATE')
    dec.ratio = DECIMATE_RATIO
    dec.use_collapse_triangulate = True

    # 5. Apply modifiers
    bpy.ops.object.modifier_apply(modifier="EdgeSplit")
    bpy.ops.object.modifier_apply(modifier="Decimate")

    # 6. Cleanup
    if 'Cube' in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects['Cube'], do_unlink=True)

    # Single material
    if len(main_obj.data.materials) > 1:
        main_obj.data.materials.clear()
        if bpy.data.materials:
            main_obj.data.materials.append(bpy.data.materials[0])

    # 7. Recalculate normals
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')

    # 8. Export
    bpy.ops.export_scene.gltf(
        filepath=OUTPUT_PATH,
        export_format='GLB',
        export_apply=True,
        use_selection=True
    )

    print(f"Done: {len(main_obj.data.vertices)} verts, {len(main_obj.data.polygons)} faces")

if __name__ == "__main__":
    main()
```

## Assimp Quick Commands

```bash
# Info dump
assimp info model.glb

# Convert GLB -> GLTF (for inspection)
assimp export model.glb model.gltf

# Convert GLTF -> GLB
assimp export model.gltf model.glb

# Validate mesh
assimp info model.glb 2>&1 | grep -E "(Vertices|Faces|Meshes|Materials)"
```

## Tuning Guide

| Problem | Adjust |
|---------|--------|
| Still too noisy | Lower `DECIMATE_RATIO` (0.2-0.3) |
| Corners still soft | Lower `SHARP_ANGLE_DEG` (20-25) |
| Lost detail | Raise `DECIMATE_RATIO` (0.5-0.7) |
| Gaps/holes appear | Raise `MERGE_DIST` (0.001) |
| Too many materials | Script consolidates to 1 automatically |

## External Tools for Heavy Lifting

- **Instant Meshes** — quad remeshing with feature alignment (better than Blender decimate)
- **QuadRemesher** (paid) — production-grade retopology
- **MeshLab** — `Filters > Remeshing > Quadric Edge Collapse` with `Preserve Boundary` + `Preserve Normal`
- **RapidCompact CLI** — automated LOD generation, hole filling, normal fixing

## Pitfalls

- **Draco compression missing** — Blender warns but exports fine; install `libdraco` for smaller files
- **`export_selected` kwarg** — use `use_selection=True` in Blender 4.x
- **Two primitives in one mesh** — AI models often embed wireframe + surface; script handles both
- **Non-manifold edges** — `assimp info` reports these; MeshLab `Clean > Remove Non-Manifold Edges` first

## Verification Checklist

- [ ] `assimp info` shows reasonable vert/face count
- [ ] Opens in Blender without errors
- [ ] Sharp corners visible in viewport (MatCap or flat shading)
- [ ] Single material slot
- [ ] No duplicate vertices (`Mesh > Cleanup > Merge by Distance` reports 0)
- [ ] Normals consistent (backface culling shows no flipped faces)