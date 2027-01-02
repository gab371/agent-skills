---
name: comfyui-pbr-textures
description: Prepares stylized or realistic material images for Blender and Three.js. Use for local ComfyUI image workflows, albedo drafts, tangent normals, roughness, AO, ORM packing and foliage alpha cards. Distinguishes estimates from authored or scanned PBR maps.
---

# ComfyUI PBR textures

`$PBR` is this skill's absolute directory. Both scripts require Python 3, Pillow and NumPy. Only the client needs local ComfyUI (`http://localhost:8188`) and the nodes and weights required by its graph. Never start a service, install models or send references elsewhere merely to use a material.

## PBR map roles

- **Albedo** (`*_albedo.png`): pure color, no baked shadows or specular (`SRGBColorSpace` in Three.js).
- **Normal** (`*_normal.png`): tangent-space, OpenGL +Y, linear.
- **Roughness** (`*_roughness.png`): grayscale; high values = matte dielectrics (prevents plastic look).
- **Metallic** (`*_metallic.png`): 0 = stone/wood/fabric; 1 = metals only.
- **ORM** (`*_orm.png`): one linear image, `R=AO`, `G=Roughness`, `B=Metallic`. Use white for absent AO. Invert glossiness before packing. Do not apply a color transform to data maps.

## When to use

- Textured PBR is required for `nintendo` and `photoreal` hero surfaces; **ComfyUI is optional**. Prefer supplied matched sets. Keep original maps, reference dimensions, source/license, seed and workflow when applicable.
- `photoreal`: use licensed scans, high-to-low bakes or authored channels. For ice, separate the rough, granular frost from polished grooves. Validate normals and roughness under grazing light. Never infer physical accuracy from filenames.
- `nintendo` or `feature`: paint larger color shapes and design relief independently. Do not turn a dark painted motif into a dent.

## Draft presets (`--preset`)

| Preset | Roughness (0–1) | Metallic | Clearcoat in Three.js |
|---|---|---|---|
| stone, terracotta, wood, plaster, fabric, foliage, asphalt | 0.68–0.96 | 0 | 0 |
| ice | 0.18–0.55 | 0 | ≤0.15 only on ice |
| paint (car body) | 0.24–0.44 | low | enamel only |
| metal | 0.24–0.46 | high | 0 |

These are starting guesses, not measurements. The offline script treats luminance as height, derives roughness and AO from it, and sets constant metalness. It does not create a clearcoat map. For final painted metal, use dielectric paint (0) and isolate bare metal (1) with a mask. Inspect a 3×3 repeat: `--make-seamless` is a blend, not a guarantee.

## Workflow A — Albedo from Qwen + estimated maps

```bash
python "$PBR/scripts/comfy_pbr_client.py" \
  --prompt "hand-painted weathered golden roof shingles, subtle moss, Nintendo Premium PBR style" \
  --preset terracotta --size 1024 --seed 42 --make-seamless \
  --out textures/roof_shingles
```

The built-in graph expects the specific Qwen model filenames in `comfy_pbr_client.py`. For image-guided edits, use `blender-comfyui-assets` in `edit` mode first, then pass its output to the offline script below.

Derive from existing images:

```bash
python "$PBR/scripts/pbr_from_albedo.py" raw/cobbles.png --preset stone --make-seamless --size 1024 --out textures/cobbles
python "$PBR/scripts/pbr_from_albedo.py" raw/pine_branch.png --preset foliage --alpha-from-black --out textures/pine_branch
```

## Workflow B — Existing ComfyUI image workflow

Export your own configured API JSON with image outputs. This example path is a placeholder. Set source images, models, seed and resolution **in the graph**:

```bash
python "$PBR/scripts/comfy_pbr_client.py" --workflow workflows/chord_pbr_api.json --out textures/custom
```

The client downloads numbered images, not GLBs. Check the graph outputs before naming channels; do not assume output order or feed existing normal/roughness maps back through the albedo estimator. Verify alignment, remove baked lighting and inspect seams. Use the native glTF path in `blender-art-factory` to preserve UVs and channels.

## Prompt guards (append to every albedo prompt)

`orthographic top-down flat diffuse albedo texture, even overcast shadowless lighting, zero cast shadows, zero specular glare, seamless tileable`

**Nintendo Premium PBR:** hand-painted, rich micro-grain, matte dry stone/plaster, stylized AAA Switch 2 art direction.

**Ultra Realistic:** photorealistic surface scan, dry matte stone/asphalt, crisp ice crystal detail, subtle wear — no HDR bloom in the texture itself.

## Three.js loading (ORM)

```js
import * as T from 'three'

export function loadPbrMaterial(loader, basePath, { repeat = [4, 4], normalScale = 1.0 } = {}) {
  const prep = (tex, srgb = false) => {
    tex.wrapS = tex.wrapT = T.RepeatWrapping
    tex.repeat.set(...repeat)
    tex.anisotropy = 8
    if (srgb) tex.colorSpace = T.SRGBColorSpace
    return tex
  }
  const map = prep(loader.load(`${basePath}_albedo.png`), true)
  const normalMap = prep(loader.load(`${basePath}_normal.png`))
  const orm = prep(loader.load(`${basePath}_orm.png`))
  return new T.MeshStandardMaterial({
    map,
    normalMap,
    normalScale: new T.Vector2(normalScale, normalScale),
    aoMap: orm,
    roughnessMap: orm,
    metalnessMap: orm,
    roughness: 1,
    metalness: 1,
  })
}
```

## Studio QA (short)

1. Squint test: grayscale thumbnail ~160 px wide — subject must separate from background before color polish.
2. One warm key, cool fill, small rim; contact shadow on ground.
3. Describe **light reaction** in prompts (“matte chalk plaster”, “brushed brass anisotropic highlights”) not vague “beautiful realistic”.
4. Hero assets: four-angle turnaround, numeric ground clip check at Y=0.