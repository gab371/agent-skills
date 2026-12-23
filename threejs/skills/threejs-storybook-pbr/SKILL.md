---
name: threejs-storybook-pbr
description: >-
  Reusable recipe for achieving bright, glare-free, cohesive Switch 2 Storybook PBR
  visuals in Three.js outdoor 3D games (high-value albedo + calm ACESFilmic exposure,
  split 1K HDRI IBL + 4K sky JPG, shadow-lifted backlit SSS shaders, selective HDR bloom
  with accurate RenderPass draw-call stats, lush 1-draw-call grass/wildflower carpets,
  and 3D-framed procedural GLSL energy pads). Use when building, styling, or upgrading
  lighting, shaders, terrain, foliage, water, or post-processing in any Three.js project.
---

# Three.js Storybook PBR

A battle-tested, 100 % free/open-source visual recipe for achieving crisp, sunlit, tactile **Switch 2 / modern stylized-AAA** graphics in Three.js without harsh cel-shading or blown-out sun glare.

Copy-pasteable implementations live in [references/storybook-snippets.ts](./references/storybook-snippets.ts).

## 1. Golden Rule: High-Value Albedo + Calm Exposure

When a scene feels too dark, **do not crank `DirectionalLight` intensity or `toneMappingExposure` above `0.95`** — that creates blinding white glare on clouds, curbs, and roads. Instead:

1. Keep **`ACESFilmicToneMapping`** at **`toneMappingExposure: 0.88–0.92`**.
2. Use a **warm-key + generous cool-sky fill** rig:
   - `HemisphereLight(0xa4dcff, 0x649a4c, 0.90)`
   - `DirectionalLight(0xfff1d6, 2.30–2.45)` (with shadow frustum centered around the player)
3. **Split sky backdrop from IBL reflections:**
   - Load a **1K `.hdr`** through `PMREMGenerator` for `scene.environment` (`environmentIntensity: 0.60–0.65`).
   - Load a **4K tonemapped `.jpg`** (`SRGBColorSpace`, `EquirectangularReflectionMapping`) for `scene.background` (`backgroundIntensity: 0.90–0.94`) so clouds stay razor-sharp at a fraction of the download cost of a 4K HDR.
4. Lift dark asset **albedos** directly (cream stone `#efe5d4`, honey timber `#dcb07c`, warm terracotta `#df6442`, slate iron `#364358` instead of `#111`).

## 2. Smooth Storybook PBR Shader (`applyStorybookPbr`)

Avoid flat 2-band cel-shading (looks dated/3DS-like and erases PBR normal maps). Instead, patch `MeshStandardMaterial` / `MeshPhysicalMaterial` via `onBeforeCompile` at `#include <lights_fragment_end>`:

- **Cool atmospheric shadow lift:** softly tint low-luminance areas toward cool indigo `(0.14, 0.22, 0.38)` so shadowed walls, trunks, and foliage stay readable and vibrant.
- **Backlit subsurface scattering (SSS):** warm sun wrap + view-opposite glow on foliage, grass blades, scarves, and banners.
- **Soft golden grazing rim:** subtle bevel separation on heroes and stone architecture.

Use a deterministic `customProgramCacheKey` per variant to prevent shader recompilation stalls.

## 3. Selective HDR Bloom + True Draw-Call Stats

- Use a `HalfFloatType` MSAA (`4×` on WebGL2) `EffectComposer`:
  - `RenderPass` → `UnrealBloomPass(res, strength=0.20, radius=0.26, threshold=1.85)` → `OutputPass` → optional grading/speed-line `ShaderPass`.
- Setting `threshold >= 1.80` ensures **only true HDR emitters** (sun glints, flames, lanterns, sparks, calibrated boost pads) glow — sky, curbs, and sunlit stone stay razor sharp.
- Set `renderer.info.autoReset = false` and wrap `RenderPass.render` to snapshot `calls` and `triangles` **before** bloom/post passes overwrite `renderer.info`.

## 4. Foliage, Terrain & Instancing Rules

- **Quantized `InstancedMesh` trap:** Never call `geometry.applyMatrix4(child.matrixWorld)` on `meshopt`-quantized `Int16` geometries. Always compose `instanceMat.multiplyMatrices(dummy.matrix, child.matrixWorld)`.
- **Alpha-cutout sorting:** On instanced foliage, force `transparent = false; alphaTest = 0.36–0.42; side = THREE.DoubleSide; depthWrite = true;` to eliminate transparent sorting bugs.
- **1-draw-call meadow carpet:** Scatter `10k–15k` multi-blade curved grass clusters with **upward-biased normals** (`(ca*0.14, 0.99, sa*0.14)`) and root→tip vertex colors for velvety wind-rippled hillsides.
- **1-draw-call wildflower carpet:** Pair with `1.5k–2.5k` 3-blossom instanced clusters colored via `setColorAt`.
- **No flat fog-wall billboards:** Avoid large semi-transparent planes drifting across valleys (they clip visibly through hills). Use `FogExp2(0xa6d2f0, 0.00055)` plus smooth elevation/distance haze inside distant mountain shaders.
- **Continuous heightfield envelopes:** Use `smoothstep` transitions for ridges and foundation pads; never write discontinuous `if (x > N) h += ...` steps that create vertical cliff holes. Keep distant horizon ridge meshes strictly outside the foreground island radius.
- **Subtle shoreline foam:** Keep ocean shader foam delicate (`max 0.35–0.42`) so inland coves stay vibrant turquoise instead of turning flat pale grey.

## 5. Crisp Procedural GLSL Energy Pads

Instead of blurry 2D canvas stickers for boost pads, portals, or landing zones:
- Surround the pad with a **beveled 3D titanium frame** (4 perimeter strips batched in `1 InstancedMesh`).
- Drive the inner quad with a **procedural GLSL `ShaderMaterial`**: anti-aliased `fwidth()` carbon micro-grid, sharp scrolling SDF chevrons, glowing edge rails, glass Fresnel sheen, and clamped HDR output (`<= 1.65`) so bloom stays tight and crisp.
