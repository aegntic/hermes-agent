# Three.js decision board

## Why

User-facing **3D decision graph** for roadmap-builder. Do **not** substitute a 2D canvas sketch when the user asked for 3D / three.js (ponytail lite once did; user rejected).

## Stack (current)

- `decide.py` embeds HTML with:
  - `importmap` → `three@0.160.0` modules from jsDelivr
  - `OrbitControls` from `three/addons/controls/OrbitControls.js`
  - `WebGLRenderer`, stage = boxes, decisions = spheres
  - Edge colors: spine / sequence / conflicts / unlocks
- Labels: canvas textures on `Sprite`s
- Layout: stages along X; decisions offset in Y/Z from graph payload

## Server

```bash
python3 decide.py --product <Name> --port 8765
```

`draw3d(graph)` rebuilds the group from `/api/state` graph nodes/edges.

## Pitfalls

- Page must be `type="module"` for importmap; mix with classic scripts carefully
- Resize: set renderer size from mount `clientWidth`/`clientHeight`
- Dispose geometries/materials on rebuild to avoid leaks
- Offline machines need vendored three (not done yet)

## Upgrade path

Force simulation, node pick raycasting, filter by distance color — only if graph density hurts.
