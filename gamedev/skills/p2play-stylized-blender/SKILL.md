---
name: p2play-stylized-blender
description: Generates 100% procedural, hand-painted stylized 3D assets and diorama renders in Blender 5.3 (Mario Kart World x Zelda OoT Switch 2 style) using curved 3D-shingled roofs, wave-rippled cloth, botanical leaf-and-petal clusters, spline-lofted organic tubes, and calibrated AgX Cycles shaders. Works cleanly with both large and compact LLMs (Qwen 35B, GLM 5.4).
---

# P2Play Stylized Blender Skill (`15/10` Switch-2 Standard)

Use this skill whenever asked to create cartoon/storybook buildings, beach huts, volcanic forges, enchanted forest structures, props, or diorama renders in Blender **with zero external downloads**.

## Core Engine
Always import from [`./scripts/stylized_engine.py`](./scripts/stylized_engine.py):
- `setup_biome_studio(preset, samples, res_x, res_y)` — presets: `"azur"`, `"volcan"`, `"emeraude"`, `"bonus"`
- `build_master_palette()` — 68+ hand-painted Cycles shaders (`Pointiness` edge highlights + colored AO + height stain + emissives + 4 translucent quartz/citrine gemstone shaders via `make_crystal_mat`)
- `make_crystal_mat(name, base_rgb, deep_rgb, glow_rgb, glow_strength)` — glass/quartz Principled BSDF (`Transmission 0.78`, `IOR 1.544`, `Roughness 0.05`, `Coat 1.0`, smooth low-freq `Noise` depth, NO Voronoi giraffe spots!)
- `AssetMesh(name, pal, collection, seed)` — multi-material BMesh builder (`.box`, `.cyl`, `.sphere`, `.quad`, `.finish`)
- Sculpting helpers: `add_shingled_curved_roof`, `add_half_timbering`, `add_corbels`, `add_plinth_and_quoins`, `add_arched_door`, `add_window`, `add_awning`, `add_turret`, `add_banner`, `add_bunting_strand`, `add_hanging_lantern`, `add_flower_box`, `add_botanical_cluster`, `add_curved_tube`, `add_wave_cloth`, `add_palm_tree`, `add_gnarled_tree`, `add_quartz_crystal`, `add_druzy_crystal_cluster`, `add_crystal_cluster`, `add_pointu_boat`, `add_barrel`.

See references before authoring custom shapes:
- [`./references/material_nodes.md`](./references/material_nodes.md)
- [`./references/geometry_recipes.md`](./references/geometry_recipes.md)
- Starter runnable script: [`./scripts/example_create_asset.py`](./scripts/example_create_asset.py)

## Mandatory Workflow (Quality Gate!)
1. **Confirm front facade faces `-Y`** (becomes `+Z` in Three.js glTF export).
2. **Never use `sky.sun_disc = True`** — `setup_biome_studio()` keeps it `False` so `AgX` renders rich, saturated golden-hour colors instead of washed-out white.
3. **Never ship bare cubes, sphere peas, or symmetric cone crystals** — bevel edges (`0.03..0.10`), flare upper floors (`taper_top=1.03`), add curved 3D roof shingles, wave-rippled cloth, and `add_botanical_cluster()` foliage. For crystals, always use **3-tier quartz clusters** via `add_quartz_crystal()` / `add_druzy_crystal_cluster()` (beveled hero prisms + beveled mid prisms + un-beveled sparkling druzy crust; keep all 4 crystal tones inside one lean `MatCrystal` slot with baked Cycles AO!).
4. **Render 1 preview image first** (`1280x720` or `1920x1080` hero close-up, Cycles Metal GPU + OIDN) and inspect it visually — **critique honestly and iterate** (remove surface noise that looks like giraffe spots or lightning worms, lower rock rims hiding druzy bases, verify silhouette read!) before batching or exporting.
5. **Save `.blend` with cleanly named collections** (`01_*`, `02_*`, ...) so artists can open, tweak, and re-export any asset individually.
6. **Verify `example_create_asset.py`** runs cleanly:
   ```bash
   blender --background --python p2play-open-assets/skill/p2play-stylized-blender/scripts/example_create_asset.py
   ```
