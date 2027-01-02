---
name: threejs-art-director
description: Directs Three.js game art, 3D props and characters from a brief. Use for direction artistique, Animated Feature, detailed stylized game worlds, ultra-realistic PBR, textures, lighting, fur, camera or rendering upgrades.
---

# Three.js art director

Goal: deliver the requested **original subject** in its actual camera, not just a plan, a new filter or the sample. Read only the step you need. `$ART` below is the absolute directory containing this file. Never write inside installed skills.

## 1 — Lock one look

Use the stated aesthetic immediately. References describe visual properties, not assets to copy or evidence of a particular engine. If unclear, ask once: “Animated Feature, detailed stylized game PBR, ultra-realistic PBR, or another reference?” Autonomous default: `nintendo`. Textures and PBR are allowed in **every** style.

- `feature` **Animated Feature** — character-first. Sculpt expressive, rounded silhouettes and broad color shapes. Contrast soft fabric or fur with a few glossy accents. Keep texture contrast quiet near the eyes. Warm key, soft fill, readable contact. Use for a film-like mascot, not by default for a detailed cartoon game.
- `nintendo` **Detailed stylized game PBR** — hand-designed shapes with physically lit, textured materials. Warm sun, cool bounce, crisp gameplay focus. Choose the treatment from the brief:
  - **Adventure** (a modern Ocarina of Time interpretation): uneven dressed stone, chipped silhouettes, moss concentrated in sheltered seams, grouped foliage and atmospheric distance. Preserve quiet areas around navigable paths.
  - **Arcade racing** (Mario Kart World reference): large color blocks, clear lane edges, chunky bevels, painted panels, rubber and exposed fasteners. Place landmarks before turns; keep high-frequency detail away from the racing line. Check readability at speed.
- `photoreal` **Ultra Realistic** — [Ice Racing](https://ice-racing.effi10.com/) or GTA 6 as visual references. **Textured PBR required.** Start with real dimensions, fabrication and material references. Separate packed snow, polished ruts and loose powder with masks affecting relief **and** roughness. In a city, distinguish paint, exposed metal, dry asphalt and puddles. Use a matching HDR environment and align directional shadows with it. The supplied procedural sky is a preview, not a captured HDRI.
- `storybook` Storybook PBR: bright sky fill, saturated blues, storybook clarity (also PBR-friendly).
- `miniature` Miniature World: tiny fasteners, fabric, wood; shallow focus **behind** the subject only — never blur gameplay-critical foreground.
- `fantasy` Twilight Fantasy: violet sky, amber pools, cyan rim; bloom on emitters.
- `cel` Ink & Cel: graphic shapes, depth outlines; vertex-color OK.
- `facets` Premium Low Poly: design planes at creation; flat normals — shaders cannot decimate geometry.
- `natural` Soft Realism: subdued gloss; stepping stone toward `photoreal`.
- Custom: pick the closest base. Extract five palette roles and one lighting cue. Set overrides in `art.json`, e.g. `{"main":"#65329a","accent":"#f9b726","sky":"#447799","ao":0.85,"glow":0.16}`.

## 2 — Choose the smallest deliverable

For assets only, go directly to `blender-art-factory`. For texture sets only, use `comfyui-pbr-textures` or the supplied source maps. For advice or skill edits, stop at the requested files. **Do not scaffold, install packages, run demos or change a game for these requests.** A preset changes lighting and palette; it cannot supply missing geometry or textures.

For a requested standalone interactive preview only:

Node 22.12+, npm, Chrome, WebGL 2. Demo in a **new** directory:

```sh
node "$ART/scripts/create.mjs" shot nintendo
cd shot
npm install
npm run palette
npm test
npm run proofs
```

Substitute `photoreal` or another look. `proofs/` contains real captures. `npm run dev` serves a live chooser. `?still=1` hides UI and freezes time. Edit `art.json`, then `npm run palette` for Blender. Keep the seed fixed while iterating.

For an **existing project** use `node "$ART/scripts/create.mjs" src/visual-kit nintendo modules`. Follow [integration recipes](integration.md). Preserve networking, physics, camera ownership, input and unrelated work.

## 3 — Build only the requested parts

1. **Assets** → for `nintendo` and `photoreal`, require UVs and matched base color, tangent normal and roughness for detailed hero surfaces. Use metalness masks for mixed surfaces, constants for uniform materials. Prefer authored maps, licensed scans or deliberate material bakes. Preserve existing textured GLBs. A luminance-derived set or generic noise is a draft, never sufficient evidence of photorealism. If source data is missing, say what is missing; don't quietly downgrade.
2. **Character** → readable face at 100 px; `velvet(parent, color, { radii, offset, count, length, width, tipColor, rimColor, rimStrength, flow, mask, zones })` on a matching base with eye/hat mask.
3. **World** → three layers; keep the middle third clear for driving; landmark every bend; ground everything non-flying.
4. **Materials and camera** → `finish`, `pbrTextures`, `stage` (lower `envIntensity` ~0.28 on matte dielectrics), `motes`, optional `chase`.
   - Dry stone, raw wood and cloth usually have broad highlights. Keep dielectric reflections; do not suppress all specular response or dim the entire environment to fix one material. Use clearcoat only for a real coating. See [map wiring](integration.md).
   - **Crisp focus:** `lens: 0` on `nintendo` and `photoreal` for asset inspection — depth from light, AO and haze, not tilt-shift blur.
5. **New subject** → replace the sample `airmail()` builder. Don't ship the bear/plane as the user's game unless requested.

## 4 — Inspect and correct without another prompt

Only when rendering is in scope: inspect one hero under neutral and target light before batching. Compare a grazing close-up and actual gameplay distance. Reject stretched UVs, reversed relief, baked highlights, visible repetition, floating parts and shimmering detail. For a game, use `threejs-frame-check` when installed. If checks were skipped, report them as unverified.

Deliver files, preview, selected look, frame cost, reproduction steps, limits. Never describe a preset as a measured quality score.

**Examples**

- “Honeywind village Switch 2 style, 60 FPS.” → `nintendo`, `pbrTextures('cobble_dry_zelda')` + baked roofs, proofs at `lens: 0`.
- “Ice rally service park, ultra real.” → `photoreal`, authored ice and snow sets, tracks with directional polish, matching overcast IBL.