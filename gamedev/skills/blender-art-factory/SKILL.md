---
name: blender-art-factory
description: Creates procedural game props and stylized asset packs in Blender 5.x, with editable collections, batched GLBs and measured budgets. Use for 3D asset generation, Blender to Three.js export, solid PBR props, or matching a threejs-art-director palette.
---

# Blender art factory

Use a fresh background Blender process. `$FACTORY` means the absolute path of this folder. Work in the requested project, **never** in an installed skill. No web downloads or accounts. If only asked to model a prop, don't modify a game.

## Run one complete example

```sh
blender --background --factory-startup --python-exit-code 1 \
  --python "$FACTORY/scripts/camera.py" -- output-camera --palette palette.json
```

`palette.json` is optional: omit `--palette palette.json` for the default teal/ivory palette. Otherwise use `npm run palette` in a `threejs-art-director` demo or supply `{"main":"#157c82","accent":"#e94335","paper":"#ffedce","ink":"#272034"}`. The script refuses an existing output directory. It writes `camera.blend`, `glb/camera.glb` and `manifest.json`. Flags after `--` belong to the script.

## Generate a different subject

1. Lock the reference camera and one scale. Decide on one silhouette cue, one moving or functional feature and one memorable fabrication detail. Reuse those cues across a family; different paint alone is not a new asset.
2. Copy [camera.py](scripts/camera.py) and [factory.py](scripts/factory.py) to a new project folder. Keep the helpers; replace `camera(palette)` with the requested subject. For multiple models use `build({"slug": lambda: model(palette), "other": lambda: other(palette)}, args.out, "pack")`. Use lowercase ASCII slugs. Keep the CLI guard and fresh output check.
3. Builders create objects in the active scene, never clear it. Model meters, Z up, front **−Y**. Keep details attached; shape readable bevels first. Use `paint` for sRGB, `block` for rounded forms, `dial` for inset hardware. For repeated detail construct one mesh with `bmesh` instead of hundreds of operators. Use deterministic seeds. Use [recipes](shapes.md) for subject-specific geometry.
4. Generate one hero before scaling out. Read `manifest.json`: `sizeXYZ` is glTF width, height, depth. Target ≤5 draws and ≤60k triangles per hero, ≤2 draws and ≤12k triangles per repeated plant. Use fewer rings, bevel segments or material categories if over. Reject missing colors, bad pivots and clipped silhouettes; never erase an error to hit a target.
5. Inspect the **export**, not just Blender. In a generated Three.js studio run `node model.mjs /absolute/path/to/model.glb`, then `npm run proofs -- --model`. Inspect `proofs/model/feature.jpg` and the chosen look at full size with razor-sharp focus (`lens: 0` — never blurry tilt-shift). Correct the largest defect, rerun in fresh output, keep before/after. Without that studio use the host GLB viewer. Confirm every part is supported, especially the far side and bottom, and thin faces survive rotation.
6. **Zero Oil / Crisp Focus rule:** keep stone, wood, plaster, roof shingles, fabric, and matte props strictly matte (`Roughness 0.72–0.92`, `Coat Weight = 0`, `Specular IOR Level <= 0.22`) so baked PBR textures never turn greasy or plastic under IBL. Reserve low roughness and specular highlights strictly for actual metal, glass, ceramic/enamel, or water.
7. Deliver the source script, editable `.blend`, GLBs, manifest, actual screenshots and any over-budget items. Don't substitute the camera for the requested model.

## Contract

`factory.py` provides two export pipelines (both reset Blender, so **background only**, preserve editable originals in marked collections, and export grounded Y=0, centered X/Z, +Z-facing static GLBs):

1. **`build(builders, out, name)`** — Fast solid vertex-color pipeline. Stores solid base tints in `COLOR_0` and groups roughness/metallicity into matte, paint, enamel, alloy and emission buckets. Intentionally drops UVs; use only opaque solid Principled colors for quick stylized props.
2. **`build_pbr(builders, out, name, tex_size=1024, samples=16, image_format="WEBP", auto_uv=True)`** (and `export_pbr(objects, path, slug, tex_size=1024, samples=16, image_format="WEBP", auto_uv=True)`) — AAA textured PBR baking pipeline. Preserves UVs (auto Smart UV Project when meshes lack UVs or combine multiple parts) and supports full procedural Blender Shader Node trees (`Noise`, `Wave`, `Voronoi`, `Brick`, `Bump`/`Normal`, `ColorRamp` patina/edge-wear, `Ambient Occlusion`, `Mix`). Bakes **Base Color**, **Roughness**, **Metallic** (when used), **Normal (Tangent space)** (when linked), and **Emission** (when used) in headless Cycles (Metal GPU if available, else CPU, denoiser off for data passes) into a single 1-draw-call Principled BSDF material and exports self-contained GLBs with `export_texcoords=True`, `export_normals=True`, `export_materials="EXPORT"`, `export_image_format="WEBP"` (or `"AUTO"`).

Neither pipeline is a converter for rigged, animated, or transparent-transmission assets — for those use Blender's native glTF export with separate pivots. Count calls after loading; shadows and effects are extra.

Example: “Make a wind-up lighthouse in miniature style.” → tapered shell, nested brass gallery, striped cap with winding key, emissive lens; compare its front and silhouette at play distance before producing variants.
