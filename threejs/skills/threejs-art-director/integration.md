# Studio recipes · Three.js r188

Each snippet uses the generated `studio/` folder. Allocate once, not per frame. Treat this as ESM; in a strict TypeScript project use the host's JS integration or add typed declarations at the boundary. No DOM ownership in the modules.

## Lighting + optics

```js
import { direction } from './studio/looks.js'
import { stage } from './studio/stage.js'
import { finish, velvet } from './studio/finish.js'
import { motes, chase } from './studio/motion.js'
import art from './art.json'

const look = direction(art.look, art.custom)
const rig = stage(renderer, scene, look, {span: 18, unit: 1, quality: art.quality})
const pollen = motes(scene, {seed: art.seed, span: 16, count: 320, color: look.paper})
const move = chase(camera, {distance: 7, rise: 3, lead: 9})
```

Start with one world unit per meter. `unit` sets the occlusion sampling scale; `span` is the light stage width, not the whole map. Use a perspective camera with standard non-logarithmic depth, near > 0, tight far. Set renderer size and camera aspect on resize. Keep the existing camera for existing games. A fresh Y-up, -Z-forward racing scene can call:

```js
function draw(seconds, dt, position, yaw, speed01, cut) {
  move(position, yaw, speed01, dt, cut) // time in seconds, yaw in radians, true cut on reset
  rig.follow(position.x, position.y, position.z)
  pollen.mesh.position.copy(position) // for a local aura; anchor in world space for environmental dust
  pollen.update(seconds)
  rig.render(camera, 28) // sharp through 28 units; omit distance to disable defocus
}
```

`stage` adds a sky dome, generated environment, fog and three lights and configures shadows and ACES. It is for a fresh scene, or **replace** conflicting lights/sky. It never enables shadow flags on meshes for you. High = HDR + 4× MSAA, half-resolution ambient obscurance and bright extraction, depth-aware bokeh and grading. `medium` drops offscreen MSAA. `low` or missing float color targets bypass the whole post stack, including cel outlines. Check `rig.hdr`. No accumulation history, ray tracing or offscreen occluders. For a host with its own lighting, use `createLens(renderer,look)` from `studio/lens.js` directly instead, then `lens.render(scene,camera,focusDistance)`. Render to the screen, not another composer; **one** final tone and sRGB transform.

## Textured surfaces

Keep imported GLB materials, UV sets, tangent handedness and texture transforms. Do not replace them with `finish()`. For a new UV-mapped mesh, use sRGB for base color, OpenGL tangent normals and linear ORM (R occlusion, G roughness, B metalness). The following assumes regular Three.js UVs and a single common UV set:

```js
const loader = new THREE.TextureLoader()
const [map, normalMap, orm] = await Promise.all(
  ['albedo', 'normal', 'orm'].map(channel => loader.loadAsync(`/textures/stone_${channel}.png`))
)
map.colorSpace = THREE.SRGBColorSpace
normalMap.colorSpace = orm.colorSpace = THREE.NoColorSpace
const stone = new THREE.MeshStandardMaterial({
  map, normalMap, aoMap: orm, roughnessMap: orm, metalnessMap: orm,
  roughness: 1, metalness: 1,
})
```

The factors multiply the maps. Without a metalness texture use `metalness: 0` for stone, rubber and opaque paint. For maps manually attached to glTF geometry match the existing `flipY` (normally false) and UV channel. Dispose shared ORM once. Check relief under raking light before adjusting strength.

`pbrTextures` from `studio/finish.js` provides procedural tiles for previews or stylized work, e.g. `const tile = pbrTextures('snow_ice', 42)`. Assign `tile.map`, `tile.normalMap` and `tile.roughnessMap` with roughness factor 1. Set metalness separately. Call `tile.dispose()` on teardown. These are not scanned materials. The example subject and look selector do not retexture imported assets.

## Surfaces and fur

```js
const paint = finish(look, 'enamel', look.main)
const plush = finish(look, 'fur', '#da833a')
// head is a Group centered on the head, not the scaled base mesh.
const coat = velvet(head, plush.color, {
  radii: [.73,.62,.60], length: .054, count: 28000, seed: art.seed,
  flow: [0,-1,-.28], far: 24,
  mask: (x,y,z) => y > .29 ? 0 : z > .42 && Math.abs(x) < .45 ? .18 : 1
})
```

Give the base ellipsoid the same radii. Call `coat.update(seconds,speed01)` in the existing frame update. `mask(x,y,z)` is called **once per candidate root**, in unscaled local units. Return 0 to omit, 1 for full length. Do not attach to a deforming skin; use rigid joints. For a custom mesh use a separate surface sampler or baked groom. Control appearance with base color, length and flow before adding density. Shader width faces the lens; roots and fine surface patterns stay attached. Use no individual ribbons in `cel` / `facets`.

`finish(look, kind, sRGB)` returns a reusable material. Kinds: `enamel`, `ceramic`, `brass`, `rubber`, `leaf`, `linen`, `timber`, `fur`, `glass` (opaque glossy lens), `light`, `paper`. Keep vertex colors when importing multicolor GLBs; do not replace them with solid swatches. For a GLB preview in a generated demo:

```sh
node model.mjs /absolute/path/model.glb
npm run proofs -- --model
npm run dev
```

Open `/?model=1`. This is an isolated turntable, not a game import. It accepts a single embedded GLB without required extensions. Mesh colors stay authored; regenerate the asset from `palette.json` to recolor it. URL look selection previews lighting; only the selected `art.json` base uses its custom overrides.

## Cost and cleanup

Read `rig.metrics` after rendering, before HUD draws. It snapshots `renderer.info.render` at the scene pass (r188 includes shadow submissions, excludes two fullscreen draws). Use `window.__gameDebug__ = Object.freeze({getMetrics:()=>({...rig.metrics})})` only if no diagnostics already exist. First instance static repeats by geometry and material; multiply the placement by the source mesh's `matrixWorld` after `updateMatrixWorld()`. Next trim distant shadows, ribbons, resolution and MSAA. Don't infer GPU time from triangle counts.

On teardown call `pollen.dispose()`, `coat.dispose()`, `rig.dispose()` and release scene-owned meshes, textures, controls and event handlers. Avoid recompiling materials during motion. Smoke-test shader chunk hooks when changing Three.js revisions.
