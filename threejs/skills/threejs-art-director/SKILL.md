---
name: threejs-art-director
description: Directs the art of a Three.js/WebGL game, scene, asset or character from one brief. Use for direction artistique, polished 3D, fur, materials, lighting, camera, particles or rendering upgrades. Ships a working studio, seven looks, custom palettes, GLB turntable and reproducible screenshots.
---

# Three.js art director

Goal: deliver the requested **original subject** in its actual camera, not just a plan, a new filter or the sample. Read only the step you need. `$ART` below is the absolute directory containing this file. Never write inside installed skills.

## 1 — Lock one look

If the user specified an aesthetic, map it without asking again. Otherwise show the [actual contact sheet](directions.jpg) and ask **one** question in their language: “Which look, or a custom reference? Default: Animated Feature.” If told to proceed autonomously use `feature`. Don't ask about implementation choices.

- `feature` Animated Feature: plump silhouettes, matte hand-crafted surfaces (`roughness: 1.05`) against selective metal/glass speculars, warm sun key, cool blue-violet ambient shadows, readable contact shadows, and razor-sharp focus (`lens: 0`).
- `storybook` Storybook PBR: sky fill, luminous leaf edges, saturated blues and warm accents; clear midground.
- `miniature` Miniature World: tiny fasteners, fabric, wood, shallow focus **behind** the subject. Never blur a landing.
- `fantasy` Twilight Fantasy: cool silhouettes against a violet sky, amber pools, cyan rim. Spend bloom on emitters.
- `cel` Ink & Cel: clean graphic shapes, few values, depth outlines. Skip individual hairs.
- `facets` Premium Low Poly: design the planes, reduce segments at creation and use flat normals. A shader cannot simplify imported geometry.
- `natural` Soft Realism: subdued palette and gloss, believable scale, roughness variation; not photorealism by itself.
- `photoreal` Ultra Realistic: balanced daylight/overcast exposure (`0.95`), crisp physical sun key and sky/horizon HDRI (`stage.js`), `ao: 1.05`, razor-sharp focus (`lens: 0`), `saturation: 0.96`, matte-safe `roughness: 1.08`, `fov: 35`, and subtle specular bloom (`glow: 0.08`).
- Custom: pick the closest base. Extract five roles (body, accent, light, dark, vegetation) and one lighting cue from the brief or supplied image. Set `custom` in `art.json`, e.g. `{"main":"#65329a","accent":"#f9b726","sky":"#447799","ao":0.85,"glow":0.16}`. Don't copy a reference scene.

## 2 — Run the kit before writing shaders

Node 22.12+, npm, Chrome, WebGL 2. Demo in a **new** directory:

```sh
node "$ART/scripts/create.mjs" shot feature
cd shot
npm install
npm run palette
npm test
npm run proofs
```

Substitute the chosen look. `proofs/` contains real captures. `npm run dev` serves a live chooser. `?still=1` hides UI and freezes time. Edit `art.json` in the generated project, then `npm run palette` to regenerate `palette.json` for Blender. Keep the seed fixed while iterating.

For an **existing project** use `node "$ART/scripts/create.mjs" src/visual-kit feature modules` instead. This creates only ESM modules and JSON, refuses existing paths and never installs a second Three.js. Inspect the render loop, color output and asset loader. Follow [integration recipes](integration.md). Preserve networking, physics, camera ownership, input and unrelated work. No second renderer, post stack or RAF. Do not touch another project without permission.

## 3 — Build only the requested parts

1. **Asset brief** → use `blender-art-factory` if installed. For broader architecture or plants, `p2play-stylized-blender` supplies shapes; its complex shaders require baking. No Blender? Use the batched geometry recipe in the generated `airmail.js`. Deliver authoring code, not an image of a model.
2. **Character** → create a readable face even at 100 px: broad skull, inset muzzle, asymmetric ear tilt, dark irises with two small glints. Give each moving joint local coordinates. Use `velvet(parent, color, { radii, offset, count, length, width, tipColor, rimColor, rimStrength, flow, mask, zones })` on a matching base with an eye/hat mask — pass `tipColor` for root-to-tip gradient, `rimStrength` for backlit fur scatter, and `zones` for multi-zone full-body fur in 1 draw call. Animate from simulation time.
3. **World** → compose three layers. Keep the middle third clear for driving. Place a unique landmark on the outside of each bend, group detail near the camera, instance repeated props. Vary silhouettes before colors. Avoid evenly spaced copies. Ground every non-flying asset.
4. **Materials and camera** → use `finish`, `pbrTextures`, `stage`, `motes` and optionally `chase` from the recipes. For rich tileable PBR surfaces without external files, call `pbrTextures(kind, seed, { size, repeat, normalStrength })` — returns `{ map, normalMap, roughnessMap, dispose }` for `wood_varnished`, `cobble_dry_zelda`, `cobble_wet`, `cobble_warm`, `brushed_brass`, `weathered_timber`, `slate_shingle`, `woven_fabric`, `painted_metal`, `snow_ice`, and `soil_grass`. Prefer tuning five palette roles and light ratios over changing GLSL. Read code only when a component is insufficient.
   - **Zero Oil / Crisp Focus rule:** keep stone, wood, plaster, roof shingles, fabric, foliage, and matte props strictly matte (`roughness 0.72–0.92`, `clearcoat: 0`) with restrained IBL (`scene.environmentIntensity = 0.28` in `stage.js`). Reserve specular reflections and subtle `clearcoat` strictly for actual metal, glass, ceramic/enamel, or water. Keep `lens: 0` on `feature` and `photoreal` for razor-sharp asset inspection — depth comes from warm sunlight, cool blue-violet ambient shadows, AO, and far atmospheric haze, never blurry tilt-shift.
5. **New subject** → replace the sample's `airmail()` call with your own builder. Don't ship the bear, plane or a turntable as the user's game. Keep the style chooser in previews, not in an existing game's UI unless requested.

## 4 — Inspect and correct without another prompt

Run the target build and tests. Capture the actual intended camera plus side, close and busiest action views. Run `threejs-frame-check` when installed. Open the images, not just the JSON. Compare silhouette, grounding, local contrast and focus to the chosen look. Correct the largest visible defect, recapture at the same seed, then repeat once if necessary. On a shader failure fix the first compiler error; do not silence it. Missing browser or GPU? Report what remains unverified.

Deliver files, a preview, the selected look, measured frame cost, how to reproduce and any limits. Separate desktop emulation from physical hardware. Never describe a style preset as a measured quality score.

**Example:** “Build a twilight observatory with a furry astronomer, tiny brass telescope and moving fireflies, 60 FPS target.” → `fantasy`, procedural observatory and masked fur, amber emitter and pale motes, desktop/mobile proofs. No interview required.
