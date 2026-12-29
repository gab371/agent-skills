---
name: project-guidelines
description: >-
  PeerKart project architecture, P2Play guardrails, Switch 2 Storybook PBR art direction,
  world spatial layout, GLB hero/landmark asset contracts, and verification runbook.
  Use whenever modifying PeerKart gameplay, P2P sync, 3D visuals, terrain, lighting,
  shaders, models, or running QA checks in peerkart-p2play.
---

# PeerKart Project Guidelines

Authoritative contract for **PeerKart** (`peerkart-p2play`): a multiplayer 3D arcade kart racer built with **Three.js `0.188.0`**, **React 19**, **Vite 8**, **TypeScript**, and **`github:gab371/p2play-core#v0.7.2`**.

## Hard Constraints

- **100 % free, open-source, zero-account stack:** Only CC0 assets (Poly Haven, Kenney, Quaternius), local Blender 5.x, and `@gltf-transform/cli`. Never add paid APIs or account-gated SDKs.
- **P2Play layer separation:**
  - `src/core/`: pure deterministic simulation (`1/60s` fixed timestep). Zero Three.js, React, DOM, or PeerJS imports.
  - `src/network/`: P2P transport via `p2play-core`. Host-authoritative validation using `senderPeerId` (never trust a `playerId` from payload).
  - `src/hooks/`: React glue and input wiring.
  - `src/components/`: UI overlays, lobby, HUD.
  - `src/game/`: Three.js renderer, shaders, procedural world, VFX, asset loaders.
- **File size budget:** Keep files `< 300` lines where practical (hard ceiling `500`).
- **Environment rules:**
  - Do **not** modify `~/.npmrc` (corporate proxy). Prefix `npx` / `npm install` with `npm_config_registry=https://registry.npmjs.org/`.
  - Leave the user's running Vite dev server at `http://localhost:5173/` untouched.
  - Keep dual builds green (`npm run build` + `npm run build:lib`).

## Hard 3D Track & Geometry Laws (Zero Tolerance)

Full contract in [`docs/quality/track-and-geometry-rules.md`](../../../docs/quality/track-and-geometry-rules.md). **Every future edit MUST obey these 6 laws:**

1. **NO terrain-wall / causeway shortcuts:** On non-Azur tracks, `applyShortcutCarve` may ONLY carve downward inside real chasms. Shortcut approaches, ramps, and landings MUST be real solid 3D timber/stone/branch/ship bridges (`>= 1.6m` thick) with piers reaching `track.killY - 10m`. Automated check in `check-terrain-audit.ts` fails on extruded dikes (`spike >= 6.0m`).
2. **NO 1 mm paper roads / see-through surfaces:** `buildBridgeCasing` emits a continuous 360° solid 3D slab (`>= 2.2m` thick, closed gap caps) on all non-coastal tracks, plus `DoubleSide` defense-in-depth on road and curb materials.
3. **NO unsealed tunnels:** `tunnelBuilder.ts` stitches portal collars **vertex-for-vertex** between `inPos` and `outPos`, adds a full-width solid `floorGeo` bridging road curb to tunnel wall (`s.y - 0.22`), and sinks feet below `track.killY - 8m/-12m`.
4. **NO floating pillars, props, or buried hazards:** Viaduct pillars (`radius >= 1.55m/1.95m`) embed inside the deck and reach `min(floorY, track.killY) - 10m`. Roadside props/braziers validate height & slope around their base. Banked hazards use `pt.y + pt.ry * lateralAmp` and track normal `(nx, ny, nz)`.
5. **Authentic Mario Kart 8 off-road & barriers:** Zero fake painted `offroad-cut` roads on Maps 2–7; bright Tier-1 cuttable terrain vs darker Tier-2 Lakitu respawn (`wallHit = 0`); `<= 15%` outer-only cliff barriers; zero barriers inside tunnels.
6. **Multi-zone / multi-surface tracks:** Every non-Azur circuit transitions across 4–5 distinct surfaces/zones per lap (never a monochrome asphalt loop).
7. **Single-source terrain height (`src/core/terrainHeight.ts`):** Off-road kart physics and Three.js terrain meshes share the exact same `sampleTrackTerrainY` / `sampleTrackTerrainNormal` (`|kart.y - visualTerrainY| < 0.05m`, flush curb seam at `roadHalfWidth + curbWidth + 0.6`).
8. **Bank-aligned triplanar tunnels:** ZERO flat `floorGeo` shelves slicing banked roads; build arches in `(rx,ry,rz)/(nx,ny,nz)` with vertex-stitched portals and world-space triplanar texture projection.
9. **Behind-the-kart drive-through QA:** Never ship from start-grid shots alone — visually inspect off-road slope, tunnel entrance/interior, overpass, and 3D shortcut bridge via Playwright + `read_file`.

## Art Direction (Switch 2 Storybook PBR)

Full palette, shader values, lighting rig numbers, and anti-patterns live in [references/art-direction.md](./references/art-direction.md).

Core principle: **High-Value Albedo + Calm Exposure**
- Achieve a bright, joyful, Nintendo Switch 2 (*Zelda OoT Remake × Mario Kart World*) look through **bright warm material albedos** (cream limestone, honey timber, terracotta roofs, sunlit emerald foliage), **not** by cranking sun intensity or exposure.
- Keep `toneMappingExposure: 0.90`, `UnrealBloomPass` threshold `1.85`, and preserve the **cracked Poly Haven asphalt road** (`roadMat`).
- Never reintroduce flat 2-band cel-shading, scalloped cone pines, off-theme palm trees, desert sand verges, or flat fog-wall billboard rectangles.

## World & Asset Contracts

### `public/assets/models/hero_kart.glb`
- Exactly **6 articulated top-level nodes:** `kart_body`, `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr`, `driver_helmet`.
- Each wheel origin centered on its **own axle** so `wheel.rotation.x` and steering `frontPivots` rotate cleanly with zero wobble.
- **Max 2 primitives per wheel** (`KartTire`, `KartRim`) to keep shadowed `RenderPass` draw calls within budget.
- Exact preserved material names (never run `--palette` merge on `hero_kart.glb`):
  `KartPaint`, `KartVisor`, `KartTrim`, `KartCarbon`, `DriverSuit`, `DriverScarf`, `KartGold`, `KartChrome`, `KartHeadlight`, `KartTaillight`, `KartThruster`, `KartTire`, `KartRim`.
- Flame cone anchors (Three.js coordinates, Blender `(x,y,z) → (x,z,-y)`):
  central reactor `(0, 0.39, -1.24)`, twin exhausts `(±0.31, 0.64, -1.30)`.

### Spatial Layout (`circuit-azur`)
- **Start gantry (`start_gantry.glb`):** open panoramic filigree arch (`apex 10.6m`); countdown bulbs at `y = 8.45, z = -0.92`.
- **Grandstand (`grandstand_hero.glb`):** oriented rectangular flat pad centered on `track.samples[6]` (`±22m × 14m` smoothed to `sStart.y - 0.55`).
- **Death Mountain (`volcano_hero.glb`):** `(28, -14, 485)`, scale `(1.05, 1.0, 1.05)`, seamless cylindrical UVs, 12-puff crater plume.
- **Hyrule Castle Citadel (`castle_citadel.glb`):** `(-115, 11.5, 148)` on broadened west shelf.
- **Windmill (`windmill_hero.glb`):** `(-38, wy - 0.6, 112)` with rotating `windmill_blades` child node.
- **Lighthouse:** perched on dry eastern hilltop `(182, lhGroundY - 0.6, -10)` (`lhGroundY ≈ 6.08m`) with `-10m` tapered stone plinth overlooking the inland turquoise cove.
- **Viaduct pillars:** only under genuinely bridged sections (`s.y > 1.4` and `s.y - terrainY > 1.8`), centered at `s.y - 6.65` so tops sit cleanly below the asphalt.
- **Distant horizon mountain ridges:** kept strictly outside `radial > 1.22` wherever `y > -2` so no misty ridge corner pokes through foreground green hills.

## Verification Runbook

Always run before finishing any change:

1. **Terrain & horizon clearance audit:**
   ```bash
   npx --yes tsx .agents/skills/project-guidelines/scripts/check-terrain-audit.ts
   ```
2. **GLB draw-call & size audit** (after adding/editing any `.glb`):
   Use the global `threejs-visual-qa` script `audit-glb-budget.mjs` on `public/assets/models`.
3. **Full lint, unit tests, dual builds & Playwright E2E:**
   ```bash
   npm run lint && npm test && npm run build && npm run build:lib && npm_config_registry=https://registry.npmjs.org/ npx playwright test
   ```
   Hard gates: `0` lint warnings/errors, `21/21` Vitest pass, `3/3` Playwright pass, `drawCalls <= 150`, `0` console/WebGL errors.
4. **Visual inspection:** Open all 4 fresh screenshots (`test-results/race-start-grid.png`, `race-drift-action.png`, `race-boost-action.png`, `race-mobile.png`) and inspect for glare, shadow crush, floating props, seam holes, or clipped foliage.

## Related Global Reusable Skills

- `threejs-storybook-pbr` — Reusable lighting, `applyStorybookPbr`, selective bloom, and GLSL boost pad patterns.
- `threejs-blender-cc0-pipeline` — Poly Haven CC0 fetcher, Blender botanical card baker/tree builder, and safe `gltf-transform` compression.
- `threejs-visual-qa` — GLB primitive/shadow budget auditor and Playwright screenshot QA workflow.

## Welded KCL Track Contract (Laws 1–10)

See `docs/quality/track-and-geometry-rules.md` (**Laws 1–10**). All new/rebuilt circuits follow the Mario Kart 8 / SuperTuxKart single-source welded architecture piloted on *Caldeira de Feu* (`crete-volcan`):
- `src/core/collisionMesh.ts` — pure deterministic KCL triangle mesh + CSR 2D spatial hash grid (`castGroundRay`, `resolveWallCollision`, `sampleFourWheelNormal`).
- `src/core/weldedVolcanoBuilder.ts` (+ `weldedMeshHelpers.ts`) — shared-vertex road/curb/terrain/tunnel/viaduct/shortcut emitter generating visual sub-meshes AND collision flags from the exact same coordinates.
- `src/game/weldedTrackRenderer.ts` — triplanar Storybook PBR renderer consuming `track.weldedGeometry` directly (~11 base draw calls, `68–79` total).
- Never revert to floating road ribbons + separate coarse terrain grids or spline-relative tilt; always verify 4-heading pitch/roll and real behind-the-kart torture shots.
