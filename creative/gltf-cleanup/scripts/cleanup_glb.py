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