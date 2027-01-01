---
name: blender-art-factory
description: Creates procedural game props in Blender 5.x with editable collections, vertex-color GLBs or Cycles-baked textured PBR exports, and measured draw budgets. Use for 3D assets, Blender to Three.js, Nintendo Premium or Ultra Realistic PBR, or matching a threejs-art-director palette.
---

# Blender art factory

Use a fresh background Blender process. `$FACTORY` means this skill's absolute directory. Work in the requested project, **never** in an installed skill. Use supplied textures or authorized, licensed sources; record origin, license and physical tile size. For a prop, deliver the prop only. No game edits or separate web app.

## Choose the material path before modeling

- **Animated Feature (`feature`)**: keep soft silhouettes and selective texture detail. Solid colors are fine where intentional. Use textured fabric, grain or fur where it helps the read.
- **Detailed stylized game (`nintendo`)**: mandatory textured PBR for hero surfaces. Sculpt major edge breaks, model joins and bevels, paint broad color variation, then add restrained normal and roughness detail. Keep the forms readable at gameplay distance.
- **Ultra-realistic (`photoreal`)**: mandatory textured PBR. Set dimensions in meters from references. Model panel thickness, seams and fasteners that affect silhouettes; bake smaller relief. Place wear where handling, runoff or contact causes it. Do not derive final physical maps solely from albedo brightness.

For either PBR direction, choose **native glTF** for existing UVs and image maps, **Cycles baking** for compatible procedural materials. A bake of uniform swatches is still a blockout.

## Optional solid-color example (not the PBR path)

```sh
blender --background --factory-startup --python-exit-code 1 \
  --python "$FACTORY/scripts/camera.py" -- output-camera --palette palette.json
```

`palette.json` is optional: omit `--palette palette.json` for the default teal/ivory palette. Otherwise use `npm run palette` in a `threejs-art-director` demo or supply `{"main":"#157c82","accent":"#e94335","paper":"#ffedce","ink":"#272034"}`. The script refuses an existing output directory. It writes `camera.blend`, `glb/camera.glb` and `manifest.json`. Flags after `--` belong to the script.

## Generate a different subject

1. Lock the reference camera and one scale. Decide on one silhouette cue, one moving or functional feature and one memorable fabrication detail. Reuse those cues across a family; different paint alone is not a new asset.
2. For procedural work copy [camera.py](scripts/camera.py) and [factory.py](scripts/factory.py) to the project. Replace the sample builder. For a textured pack import `build_pbr` and use `build_pbr({"slug": lambda: model(palette)}, args.out, "pack", tex_size=2048, image_format="AUTO")`. Use lowercase ASCII slugs and a fresh output directory.
3. Builders create objects in the active scene, never clear it. Model meters, Z up, front **−Y**. Keep details attached; shape readable bevels first. Use `paint` for sRGB, `block` for rounded forms, `dial` for inset hardware. For repeated detail construct one mesh with `bmesh` instead of hundreds of operators. Use deterministic seeds. Use [recipes](shapes.md) for subject-specific geometry.
4. Generate one hero before scaling out. Read `manifest.json`: `sizeXYZ` is glTF width, height, depth. Target ≤5 draws and ≤60k triangles per hero, ≤2 draws and ≤12k triangles per repeated plant. Use fewer rings, bevel segments or material categories if over. Reject missing colors, bad pivots and clipped silhouettes; never erase an error to hit a target.
5. Inspect the **export** in the existing viewer when allowed. Confirm the material slots actually reference the intended images, UV scale and orientation survive, and highlights move under a rotating light. Texture count alone proves none of these. Check silhouette, backside, grounding and seams.
6. Deliver source, editable `.blend`, GLBs, maps and provenance, budgets and any limitations. Include screenshots only when captured.

## Contract

**Native glTF for authored sets.** Preserve source UV names, seams, pivots and texture transforms. Use one Principled BSDF per material. Link sRGB base color to Base Color. Feed Non-Color OpenGL (+Y) tangent normals through Normal Map, not directly to Normal. Split Non-Color ORM with Separate Color: G → Roughness, B → Metallic, R → Occlusion on the glTF Material Output group if available. Never multiply AO into base color. For separate maps, pack matching resolutions and UVs first. Export embedded GLB with UVs, normals, tangents and materials enabled; use lossless data textures. Use native export for rigs, moving parts, alpha, transmission and coat layers as well.

**Procedural helpers.** `build` and `build_pbr` reset Blender in background mode, preserve editable originals in collections, and export centered static GLBs grounded at Y=0 (author facing −Y for glTF +Z).

1. **`build(builders, out, name)`** — Fast solid vertex-color pipeline. Stores solid base tints in `COLOR_0` and groups roughness/metallicity into matte, paint, enamel, alloy and emission buckets. Intentionally drops UVs; use only opaque solid Principled colors for quick stylized blockouts and `cel` / `facets` looks.
2. **`build_pbr(...)`** / **`export_pbr(...)`** — Cycles atlas for static, opaque, single-Principled materials. Bakes base color and roughness, metallic and emission when used, and tangent normals **only if Normal is linked**. Connect authored bump detail before baking. No AO pass. `auto_uv=True` reprojects missing UVs **or joined parts**, so it can change texture placement. Use `auto_uv=False` only with an already packed, non-overlapping shared atlas with padding. Joining can also change generated/object coordinates. Use `image_format="AUTO"` for the bundled viewer; WebP may require an extension it rejects.

Example: “Make a wind-up lighthouse in miniature style.” → tapered shell, nested brass gallery, striped cap with winding key, emissive lens; compare its front and silhouette at play distance before producing variants.
