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
5. Inspect the **export**, not just Blender. In a generated Three.js studio run `node model.mjs /absolute/path/to/model.glb`, then `npm run proofs -- --model`. Inspect `proofs/model/feature.jpg` and the chosen look at full size. Correct the largest defect, rerun in fresh output, keep before/after. Without that studio use the host GLB viewer. Confirm every part is supported, especially the far side and bottom, and thin faces survive rotation.
6. Deliver the source script, editable `.blend`, GLBs, manifest, actual screenshots and any over-budget items. Don't substitute the camera for the requested model.

## Contract

`build()` resets Blender, so **background only**. It preserves editable originals in marked collections; each GLB is an evaluated static copy, centered X/Z and grounded Y=0, facing +Z. The exporter stores solid base tints in `COLOR_0` and groups roughness/metallicity into matte, paint, enamel, alloy and emission buckets. It intentionally drops UVs. Use only opaque solid Principled colors. This is **not** a converter for textured, transparent, rigged, animated or studio-shaded assets. For those use Blender's native glTF export with material baking and separate pivots. Count calls after loading; shadows and effects are extra.

Example: “Make a wind-up lighthouse in miniature style.” → tapered shell, nested brass gallery, striped cap with winding key, emissive lens; compare its front and silhouette at play distance before producing variants.
