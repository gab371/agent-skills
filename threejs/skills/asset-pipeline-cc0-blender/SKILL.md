---
name: asset-pipeline-cc0-blender
description: >-
  Sources free CC0/no-account 3D assets (Kenney, Quaternius, Poly Haven, ambientCG,
  manual Poly Pizza), cleans and prepares kart/track meshes in Blender via
  mcp-for-blender (origin, scale, wheel separation, decimation, PBR materials),
  and optimizes exported .glb files with @gltf-transform/cli for Three.js / P2Play.
  Use when adding, importing, rigging, cleaning, decimating, or optimizing 3D models,
  textures, HDRIs, or kart/track assets without paid APIs or accounts.
---

# Asset Pipeline: CC0 + Blender + glTF-Transform

Prepares **100 % free, zero-account, web-ready `.glb` assets** for PeerKart (Three.js + `hub-p2play`). Use `threejs-asset-pipeline` alongside this skill for Three.js loader setup (Draco/Meshopt/KTX2).

## Approved Zero-Account Sources

| Source | Content | License | Account needed? |
| --- | --- | --- | --- |
| **Kenney** (`kenney.nl`) | Modular kits, cars, tracks, UI, audio SFX | CC0 | No (direct ZIP) |
| **Quaternius** (`quaternius.com` / Itch.io) | Stylized low-poly vehicle & nature packs | CC0 | No |
| **Poly Haven** (`polyhaven.com`) | HDRIs (1K/2K), PBR textures, props | CC0 | No (also via `mcp-for-blender`!) |
| **ambientCG** (`ambientcg.com`) | PBR materials (albedo, normal, roughness, AO) | CC0 | No |
| **Poly Pizza** (`poly.pizza`) | Low-poly `.glb` models (prefer `CC0` filter) | CC0 or CC-BY | No for web download *(API key requires login — skip API, download `.glb` manually if needed)* |
| **Blockbench** (`blockbench.net`) | Stylized low-poly modeling + pixel textures | GPL-3.0 | No (desktop or web) |

**Hard rules:**
- Never add paid/cloud 3D generators (Meshy, Tripo cloud, Rodin, Sketchfab paid, etc.).
- Whenever using a **CC-BY** asset (e.g. from Poly Pizza), record its creator, title, source URL, and license in `public/assets/ATTRIBUTION.md`. Prefer **CC0** so no credit is required.
- For HDRIs and textures from Poly Haven inside Blender, keep resolution at **1K or 2K** (4K balloons download and VRAM on web/mobile).

## Triangle & Texture Budgets (Web Arcade / Mobile Friendly)

| Asset type | Triangle budget | Texture cap | Notes |
| --- | --- | --- | --- |
| Hero kart (with 4 wheels) | 3k – 12k tris | `1024×1024` WebP | Separate wheels for spin/steer! |
| Item / pickup / prop | 300 – 2k tris | `512×512` WebP | Batch repeated props via `InstancedMesh` |
| Track surface / barriers | 5k – 25k tris | Tileable `1024×1024` | Keep collision proxies simpler than visual mesh |
| Sky / lighting HDRI | — | `1024×512` or `2048×1024` | Pre-filter via `PMREMGenerator` |

## Blender Cleanup Workflow (via `mcp-for-blender`)

Before running `execute_blender_code`, save a backup `.blend` file.

1. **Import & inspect:** Load `.glb`, `.fbx`, `.obj`, or `.blend`. Check triangle count, bounding box dimensions, materials, and UV maps.
2. **Separate moving kart parts (mandatory for karts):**
   - Body mesh: `chassis`
   - Wheels: `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr` (each with origin centered on its **own wheel axle** so Three.js can spin/steer cleanly!)
   - Optional steering wheel / exhaust anchor empties: `steering_wheel`, `exhaust_l`, `exhaust_r`, `driver_seat`
3. **Normalize scale, orientation & pivot:**
   - Apply rotation & scale (`Ctrl+A`).
   - Use **meters** (arcade kart target length ~`2.4–2.8 m`, width ~`1.6–1.8 m`).
   - Ground the kart bottom / tire bottoms at Blender `Z = 0` (`Y = 0` after glTF Y-up export), centered on X/Y.
   - Standardize forward axis consistently across all karts (glTF export default maps Blender `-Y` to glTF `+Z`; confirm facing direction visually in Blender viewport screenshot!).
4. **Decimate & polish (especially for Colab / AI-generated meshes):**
   - Use [kart_cleanup.py](./scripts/kart_cleanup.py) inside Blender (or via `blender --background --python`) to inspect stats, apply transforms, ground to `Z = 0`, optionally apply a `DECIMATE` modifier if over triangle budget, and export `.glb`.
   - Use `mcp-for-blender` viewport screenshots (front, 3/4, top, wireframe) to verify silhouettes and shading normals (`Smooth` with weighted/auto-smooth angles, no black inside-out faces).
5. **Export `.glb`:** Y-up enabled, apply modifiers, include UVs/normals/materials, skip cameras/lights/unused collections.

## Optimization & Validation (CLI)

Always inspect before and after compressing with `@gltf-transform/cli`:

```bash
npx @gltf-transform/cli inspect input.glb
npx @gltf-transform/cli optimize input.glb output.glb \
  --compress meshopt \
  --texture-compress webp \
  --texture-size 1024
npx @gltf-transform/cli validate output.glb
npx @gltf-transform/cli inspect output.glb
```

*(Prefer `meshopt` for animated/fast-decode assets; `draco` only for heavy static geometry. Ensure the matching decoder is wired in Three.js — see `threejs-asset-pipeline`.)*

## Completion Checklist

- [ ] Asset origin/license verified (CC0, or recorded in `public/assets/ATTRIBUTION.md`).
- [ ] Scale, ground contact (`Y = 0`), and forward direction verified.
- [ ] Wheels separated with centered axle origins (for karts).
- [ ] `gltf-transform validate` passes with zero errors; file size and triangle budget respected.
- [ ] Checked visually in Blender screenshot and/or Three.js runtime capture.
