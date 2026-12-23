---
name: threejs-visual-qa
description: >-
  Reusable visual QA and draw-call budget workflow for Three.js browser games:
  audits GLB primitive/shadow draw-call counts before loading, exposes lightweight
  read-only renderer telemetry, runs headless Playwright desktop/mobile checks, and
  enforces a concrete screenshot defect checklist (glare, shadow crush, fog walls,
  floating props, backface holes, flat foliage). Use before shipping or after any
  visual/3D asset change in Three.js.
---

# Three.js Visual QA & Budget Audit

Catches performance explosions and visual artifacts **before** they reach players.

## 1. Audit GLB Draw-Call & Size Budget

Run [audit-glb-budget.mjs](./scripts/audit-glb-budget.mjs) on your models folder whenever adding or rebuilding `.glb` assets:

```bash
node <skill-dir>/scripts/audit-glb-budget.mjs ./public/assets/models --max-prims 12 --max-kb 350
```

Why this matters: **every mesh primitive with `castShadow = true` renders twice inside `RenderPass`** (once into the shadow map, once into the main camera). A single hero vehicle with 35 primitives consumes **~70 draw calls** on its own! Keep moving wheels to `<= 2` materials (`Tire` + `Rim`) and batch repeated scenery via `InstancedMesh`.

## 2. Expose Lightweight Read-Only Debug Telemetry

Gate behind dev/test or keep strictly read-only on `window.__gameDebug__`:

```ts
getMetrics: () => ({
  drawCalls: sceneStats.drawCalls, // captured inside RenderPass BEFORE bloom/post!
  triangles: sceneStats.triangles,
  fps: Math.round(fpsSmoothed),
  assetsReady: hdriReady && modelsReady && pbrReady,
  hasHeroModel: heroTemplate !== null,
});
```

## 3. Automated Browser & Mobile Gate (Playwright)

Verify all of the following in CI or locally:
- Zero `console.error`, zero `pageerror`, zero WebGL shader compile warnings.
- `drawCalls <= 150` (ideally `< 120` for mobile headroom).
- Desktop `1280×720` screenshots covering: start/idle framing, mid-action/drift framing (showing interactive pads & VFX), peak-speed/boost framing.
- Mobile landscape `844×390` check: `document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1`.

## 4. Ruthless Screenshot Inspection Checklist

Open every screenshot at high resolution and verify each line:

- **Glare vs Albedo:** Are sky clouds, curbs, and road markings crisp without blinding white halos? If washed out, lower `toneMappingExposure` and lift material albedos instead.
- **Shadow readability:** Are shadowed guardrails, tree trunks, and building walls colored and readable (not solid `#000` slabs)?
- **Fog & horizon:** Are there any flat transparent mist rectangles clipping hills? Do any distant mountain ridge edges poke through foreground slopes like grey "holes"?
- **Grounding & intersections:** Do towers/lighthouses/cottages sit solidly in terrain (with deep foundations), never floating above water or clipping steps? Do bridge pillars stay below the road deck?
- **Geometry seams & normals:** Check cones/mountains for vertical UV seams or backface-culled rectangular holes.
- **Foliage silhouette from low camera:** Do pine/oak cards look full from player eye height (no edge-on horizontal gaps or zebra-ring bark)?
- **VFX & skidmarks:** Are particles soft/crisp without sharp diamond clutter, flames aligned to exhaust nozzles, and tire ribbons free of dark overlapping stripes?
