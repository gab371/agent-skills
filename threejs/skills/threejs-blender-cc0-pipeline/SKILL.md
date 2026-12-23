---
name: threejs-blender-cc0-pipeline
description: >-
  Reusable 100% free, zero-account 3D asset pipeline for Three.js games using Poly Haven
  CC0 assets, Blender 5.x headless Cycles botanical card baking & arched-card tree
  assembly, and safe @gltf-transform/cli meshopt compression without UV stripping or
  material-palette merging. Use whenever sourcing CC0 textures/HDRIs/models, building
  stylized trees/vehicles/landmarks in Blender, or optimizing .glb files for WebGL.
---

# Three.js Blender + Poly Haven CC0 Pipeline

End-to-end **zero-cost, zero-account** asset production pipeline that produces crisp, lightweight, web-ready `.glb` models and PBR textures for any Three.js project.

## Included Scripts

| Script | Purpose |
| --- | --- |
| [fetch-polyhaven.mjs](./scripts/fetch-polyhaven.mjs) | Fetches 1K PBR sets (`diff`/`nor`/`rough`), 1K HDRI IBL + 4K tonemapped sky JPG, and size-guarded glTF models from Poly Haven CC0. |
| [bake-foliage-cards.py](./scripts/bake-foliage-cards.py) | Bakes crisp `1024×1024` transparent botanical branch cards (`pine_bough_diff.png`, `oak_foliage_diff.png`) in Blender Cycles CPU in ~4s. |
| [build-foliage-trees.py](./scripts/build-foliage-trees.py) | Builds lightweight arched-card conifer & oak `.glb` trees (`~12–14 KB` compressed) with vertical bark UVs, alternating-roll boughs, and vertex-color AO. |
| [optimize-glb.sh](./scripts/optimize-glb.sh) | Safe `@gltf-transform/cli` wrapper avoiding UV-stripping (`prune`) and material-name-merging (`palette`) bugs. |

## Quick Workflow

### 1. Fetch CC0 Sky, PBR Textures & Models
```bash
node <skill-dir>/scripts/fetch-polyhaven.mjs \
  --out ./public/assets \
  --hdri kloofendal_48d_partly_cloudy_puresky \
  --sky4k kloofendal_48d_partly_cloudy_puresky \
  --tex castle_brick_01:stone,clay_roof_tiles_02:roof,brown_planks_05:timber,leafy_grass:meadow,rock_face_03:rockface \
  --models rock_moss_set_01:ph_moss_rock,shrub_02:ph_shrub,fern_02:ph_fern,street_lamp_02:ph_lamp \
  --max-mb 15
```
*Trap avoided:* Some Poly Haven foliage models (`pine_tree_01`, `fir_tree_01`) exceed **450–900 MB** raw. `--max-mb` checks file sizes before downloading.

### 2. Bake Botanical Foliage Cards & Build Arched-Card Trees
```bash
blender --background --python <skill-dir>/scripts/bake-foliage-cards.py -- \
  --out ./public/assets/textures --res 1024 --samples 16 --exposure -0.10

blender --background --python <skill-dir>/scripts/build-foliage-trees.py -- \
  --out ./scratch/raw_trees
```
Inspect both generated PNGs before wiring them into Three.js — confirm crisp organic alpha silhouettes and luminous emerald/olive interior shadows (no pastel washout, no black crush).

### 3. Safe `.glb` Optimization (Avoid the 2 Classic Traps)
- **Procedural / Blender-authored GLBs without embedded textures:** Use `procedural` mode (`gltf-transform meshopt`), because `optimize`'s `prune` strips `TEXCOORD_0` when no image textures are attached!
- **Textured GLBs where material names matter in Three.js:** Use `textured` mode, which always passes `--palette false` so material names (`KartPaint`, `KartTire`, etc.) survive intact.

```bash
<skill-dir>/scripts/optimize-glb.sh \
  procedural ./scratch/raw_trees/hyrule_pine_raw.glb ./public/assets/models/hyrule_pine.glb

<skill-dir>/scripts/optimize-glb.sh \
  textured ./scratch/ph_raw/ph_moss_rock.gltf ./public/assets/models/ph_moss_rock.glb
```

## Blender Modeling Rules for WebGL Games

- **Coordinate mapping (`export_yup=True`):** Blender `(x, y, z)` → Three.js `(x, z, -y)` (forward `-Y` in Blender becomes `+Z` in Three.js).
- **Articulated wheels / moving parts:** Separate each moving part into its own top-level node centered on its **own rotation axle**; limit wheels to `<= 2` materials (`Tire` + `Rim`) because shadow-casting meshes double draw calls inside `RenderPass`.
- **Bark UVs on trunks:** Swap `(u, v) → (v, u)` so horizontal plank/wood textures run vertically up trunks instead of zebra rings.
- **Pine & oak cards:** Pitch lower pine whorls steeply (`-0.55` to `-0.62`) with alternating side-roll so canopies look full from low chase cameras with zero edge-on gaps.
- **Cylindrical UVs on mountains/volcanoes:** Avoid box UVs on radial cones (prevents vertical seams); compute polar `(u, v)` directly and run `bmesh.ops.recalc_face_normals`.
- **Meshopt `InstancedMesh`:** In Three.js, never call `geometry.applyMatrix4(child.matrixWorld)` on quantized `Int16` buffers — compose `instanceMat.multiplyMatrices(dummy.matrix, child.matrixWorld)`.
