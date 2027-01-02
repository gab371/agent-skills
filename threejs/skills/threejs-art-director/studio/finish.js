import * as T from 'three'

const recipes = {
  enamel: [0.24, 0.19, 0.45],
  brass: [0.28, 0.82, 0],
  ceramic: [0.22, 0, 0.4],
  rubber: [0.83, 0, 0],
  matte: [0.86, 0, 0],
  stone: [0.84, 0, 0],
  leaf: [0.74, 0, 0],
  linen: [0.89, 0, 0],
  timber: [0.78, 0, 0],
  fur: [0.93, 0, 0],
  glass: [0.085, 0.34, 0.6],
  light: [0.28, 0, 0],
  paper: [0.82, 0, 0],
}

export function finish(look, kind, color) {
  if (!Object.hasOwn(recipes, kind)) throw new Error(`Unknown finish ${kind}`)
  const [rough, metal, coat] = recipes[kind]
  const m = new T.MeshPhysicalMaterial({
    color,
    roughness: Math.min(1, rough * look.roughness),
    metalness: metal,
    clearcoat: coat,
    clearcoatRoughness: 0.18,
    flatShading: look.flat,
    side: kind === 'leaf' ? T.DoubleSide : T.FrontSide,
  })
  if (kind === 'light') {
    m.emissive.set(color)
    m.emissiveIntensity = 4.8
  }
  const texture =
    {
      linen: `diffuseColor.rgb*=1.+.13*sin(q.x*337.)*cos(q.y*337.)*band;`,
      timber: `float grain=sin(78.*q.z+3.*sin(q.x*2.+sin(18.*q.z))+q.y*41.);
      diffuseColor.rgb*=1.+.085*grain+.043*sin(q.z*354.+grain*3.)*band;`,
      brass: `roughnessFactor+=.095*band*(fract(sin(floor((q.y+q.z*.18)*242.))*271.)-.5);`,
      fur: `diffuseColor.rgb*=1.+.14*band*sin(241.*q.x+8.*sin(q.y*6.)+q.z*21.)*sin(93.*q.x+q.z*52.);`,
      rubber: `diffuseColor.rgb*=1.+.1*band*sin(271.*q.y)*cos(241.*q.z);`,
    }[kind] ?? ''
  const wrap = kind === 'leaf' || kind === 'fur' || kind === 'linen'
  if (!texture && !wrap) return m
  m.customProgramCacheKey = () => `surface-${kind}`
  m.onBeforeCompile = (s) => {
    s.vertexShader =
      'varying vec3 bindPos;\n' +
      s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nbindPos=position;')
    s.fragmentShader =
      'varying vec3 bindPos;\n' +
      s.fragmentShader
        .replace(
          '#include <roughnessmap_fragment>',
          `#include <roughnessmap_fragment>
        vec3 q=bindPos;
        float band=1.-smoothstep(.004,.024,length(fwidth(q)));
        ${texture}`,
        )
        .replace(
          '#include <opaque_fragment>',
          `${
            wrap
              ? `
        float fuzz=1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.);
        outgoingLight+=fuzz*fuzz*(diffuseColor.rgb*.39+vec3(.064,.046,.035));
        #if NUM_DIR_LIGHTS > 0
          outgoingLight+=diffuseColor.rgb*.29*max(0.,-dot(normal,directionalLights[0].direction));
        #endif`
              : ''
          }
        #include <opaque_fragment>`,
        )
  }
  return m
}

export function random(seed = 73) {
  return () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296
}

// ---------------------------------------------------------------------------
// Procedural tileable PBR texture generator (albedo + normalMap + roughnessMap)
// ---------------------------------------------------------------------------
const PBR_KINDS = new Set([
  'wood_varnished',
  'cobble_dry_zelda',
  'cobble_wet',
  'cobble_warm',
  'brushed_brass',
  'weathered_timber',
  'slate_shingle',
  'woven_fabric',
  'painted_metal',
  'snow_ice',
  'soil_grass',
])

function hash2i(ix, iy, seed) {
  let h = Math.imul(ix | 0, 374761393) ^ Math.imul(iy | 0, 668265263) ^ Math.imul(seed | 0, 1442695041)
  h = Math.imul(h ^ (h >>> 13), 1274126177)
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296
}

function tileNoise(u, v, px, py, seed) {
  const x = u * px,
    y = v * py
  const x0 = Math.floor(x),
    y0 = Math.floor(y)
  const fx = x - x0,
    fy = y - y0
  const sx = fx * fx * (3 - 2 * fx),
    sy = fy * fy * (3 - 2 * fy)
  const ix0 = ((x0 % px) + px) % px,
    ix1 = (ix0 + 1) % px
  const iy0 = ((y0 % py) + py) % py,
    iy1 = (iy0 + 1) % py
  const a = hash2i(ix0, iy0, seed),
    b = hash2i(ix1, iy0, seed)
  const c = hash2i(ix0, iy1, seed),
    d = hash2i(ix1, iy1, seed)
  return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy
}

function tileFbm(u, v, fx, fy, octaves, seed) {
  let sum = 0,
    amp = 0.5,
    norm = 0
  for (let o = 0; o < octaves; o++) {
    sum += amp * tileNoise(u, v, fx << o, fy << o, seed + o * 97)
    norm += amp
    amp *= 0.5
  }
  return sum / norm
}

function tileVoronoi(u, v, cx, cy, jitter, seed) {
  const x = u * cx,
    y = v * cy
  const ix = Math.floor(x),
    iy = Math.floor(y)
  let d1 = 9,
    d2 = 9,
    id = 0
  for (let dy = -1; dy <= 1; dy++) {
    for (let dx = -1; dx <= 1; dx++) {
      const gx = (((ix + dx) % cx) + cx) % cx
      const gy = (((iy + dy) % cy) + cy) % cy
      const ox = 0.5 + (hash2i(gx, gy, seed) - 0.5) * jitter
      const oy = 0.5 + (hash2i(gx, gy, seed + 311) - 0.5) * jitter
      const px = ix + dx + ox - x
      const py = iy + dy + oy - y
      const d = Math.hypot(px, py)
      if (d < d1) {
        d2 = d1
        d1 = d
        id = hash2i(gx, gy, seed + 733)
      } else if (d < d2) {
        d2 = d
      }
    }
  }
  return { d1, edge: d2 - d1, id }
}

function makeTexture(rgba, size, srgb, repeat) {
  let tex
  if (typeof OffscreenCanvas !== 'undefined') {
    const canvas = new OffscreenCanvas(size, size)
    const ctx = canvas.getContext('2d')
    ctx.putImageData(new ImageData(new Uint8ClampedArray(rgba.buffer), size, size), 0, 0)
    tex = new T.CanvasTexture(canvas)
  } else if (typeof document !== 'undefined') {
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = size
    const ctx = canvas.getContext('2d')
    ctx.putImageData(new ImageData(new Uint8ClampedArray(rgba.buffer), size, size), 0, 0)
    tex = new T.CanvasTexture(canvas)
  } else {
    tex = new T.DataTexture(rgba, size, size, T.RGBAFormat)
  }
  tex.wrapS = tex.wrapT = T.RepeatWrapping
  tex.repeat.set(repeat[0], repeat[1])
  tex.anisotropy = 4
  tex.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace
  tex.needsUpdate = true
  return tex
}

const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x)
const lerp = (a, b, t) => a + (b - a) * t
const smooth = (e0, e1, x) => {
  const t = clamp01((x - e0) / (e1 - e0))
  return t * t * (3 - 2 * t)
}

export function pbrTextures(
  kind,
  seed = 42,
  { size = 512, repeat = [1, 1], normalStrength = 2.4 } = {},
) {
  if (!PBR_KINDS.has(kind)) throw new Error(`Unknown pbrTextures kind: ${kind}`)
  const n = size * size
  const albedo = new Uint8Array(n * 4)
  const rough = new Uint8Array(n * 4)
  const height = new Float32Array(n)

  for (let y = 0; y < size; y++) {
    const v = y / size
    for (let x = 0; x < size; x++) {
      const u = x / size
      const idx = y * size + x
      let r = 0.5,
        g = 0.5,
        b = 0.5,
        h = 0.5,
        ro = 0.5

      if (kind === 'wood_varnished') {
        const warp = tileFbm(u, v, 3, 6, 3, seed)
        const rings = 0.5 + 0.5 * Math.sin((u * 14 + warp * 3.8) * Math.PI * 2)
        const fiber = tileFbm(u, v, 32, 4, 3, seed + 19)
        const plank = Math.abs(((u * 4) % 1) - 0.5) * 2
        const seam = smooth(0.94, 0.99, plank)
        const tone = clamp01(rings * 0.65 + fiber * 0.35)
        r = lerp(0.32, 0.66, tone) * (1 - seam * 0.55)
        g = lerp(0.14, 0.34, tone) * (1 - seam * 0.55)
        b = lerp(0.05, 0.13, tone) * (1 - seam * 0.55)
        h = (0.55 + 0.25 * rings + 0.2 * fiber) * (1 - seam * 0.7)
        ro = clamp01(0.19 + (1 - rings) * 0.12 + seam * 0.35)
      } else if (kind === 'cobble_dry_zelda') {
        const cell = tileVoronoi(u, v, 7, 7, 0.62, seed)
        const grain = tileFbm(u, v, 18, 18, 3, seed + 41)
        const weather = tileFbm(u, v, 5, 5, 3, seed + 97)
        const mossMask = smooth(0.56, 0.78, tileFbm(u, v, 4, 4, 3, seed + 151))
        const stone = smooth(0.035, 0.145, cell.edge)
        const crown = clamp01(1 - cell.d1 * 1.1)
        // Warm sandstone to cool slate stone variation, hand-laid matte finish
        const warmMix = cell.id
        const stoneR = lerp(0.46, 0.64, warmMix) + (grain - 0.5) * 0.08 + (weather - 0.5) * 0.06
        const stoneG = lerp(0.44, 0.58, warmMix) + (grain - 0.5) * 0.07 + (weather - 0.5) * 0.05
        const stoneB = lerp(0.41, 0.49, warmMix) + (grain - 0.5) * 0.06 + (weather - 0.5) * 0.04
        const mortarR = lerp(0.35, 0.25, mossMask)
        const mortarG = lerp(0.33, 0.34, mossMask)
        const mortarB = lerp(0.28, 0.19, mossMask)
        r = lerp(mortarR, stoneR, stone)
        g = lerp(mortarG, stoneG, stone)
        b = lerp(mortarB, stoneB, stone)
        h = stone * (0.42 + 0.44 * crown + 0.14 * grain)
        ro = clamp01(lerp(0.92, 0.78 + grain * 0.11, stone))
      } else if (kind === 'cobble_wet' || kind === 'cobble_warm') {
        const wet = kind === 'cobble_wet'
        const cell = tileVoronoi(u, v, 7, 7, 0.72, seed)
        const grain = tileFbm(u, v, 16, 16, 3, seed + 41)
        const stone = smooth(0.04, 0.16, cell.edge)
        const crown = clamp01(1 - cell.d1 * 1.15)
        if (wet) {
          const puddle = smooth(0.54, 0.74, tileFbm(u, v, 3, 3, 3, seed + 83))
          const shade = lerp(0.28, 0.46, cell.id) + (grain - 0.5) * 0.08
          r = lerp(0.16, shade * 0.92, stone) * (1 - puddle * 0.18)
          g = lerp(0.17, shade * 0.96, stone) * (1 - puddle * 0.16)
          b = lerp(0.19, shade * 1.05, stone) * (1 - puddle * 0.12)
          h = stone * (0.45 + 0.45 * crown + 0.1 * grain)
          ro = clamp01(lerp(0.68, lerp(0.76, 0.34, puddle), stone))
        } else {
          const hue = cell.id
          const baseR = lerp(0.54, 0.76, hue) + (grain - 0.5) * 0.09
          const baseG = lerp(0.43, 0.61, hue) + (grain - 0.5) * 0.08
          const baseB = lerp(0.32, 0.45, hue) + (grain - 0.5) * 0.06
          r = lerp(0.38, baseR, stone)
          g = lerp(0.32, baseG, stone)
          b = lerp(0.25, baseB, stone)
          h = stone * (0.4 + 0.48 * crown + 0.12 * grain)
          ro = clamp01(lerp(0.92, 0.74 + grain * 0.16, stone))
        }
      } else if (kind === 'brushed_brass') {
        const brush = tileFbm(u, v, 4, 64, 3, seed)
        const patina = tileFbm(u, v, 4, 4, 3, seed + 53)
        const micro = tileNoise(u, v, 16, 128, seed + 101)
        const t = clamp01(brush * 0.7 + micro * 0.3)
        r = lerp(0.72, 0.93, t) * lerp(0.9, 1.04, patina)
        g = lerp(0.53, 0.75, t) * lerp(0.88, 1.02, patina)
        b = lerp(0.18, 0.34, t) * lerp(0.85, 1.0, patina)
        h = 0.5 + (brush - 0.5) * 0.3 + (micro - 0.5) * 0.15
        ro = clamp01(0.18 + (1 - t) * 0.16 + (1 - patina) * 0.08)
      } else if (kind === 'weathered_timber') {
        const plankIdx = Math.floor(v * 5)
        const plankV = (v * 5) % 1
        const seam = 1 - smooth(0.02, 0.06, Math.min(plankV, 1 - plankV))
        const pRand = hash2i(plankIdx, 3, seed)
        const grain = tileFbm(u + pRand, v, 6, 42, 4, seed + 17)
        const knots = smooth(0.72, 0.88, tileNoise(u, v, 8, 10, seed + 71))
        const bleach = tileFbm(u, v, 3, 6, 2, seed + 131)
        const tone = clamp01(grain * 0.7 + bleach * 0.3 - knots * 0.35)
        r = lerp(0.24, 0.52, tone) * (1 - seam * 0.65)
        g = lerp(0.19, 0.43, tone) * (1 - seam * 0.65)
        b = lerp(0.14, 0.34, tone) * (1 - seam * 0.65)
        h = (0.35 + 0.55 * grain - knots * 0.2) * (1 - seam * 0.8)
        ro = clamp01(0.72 + (1 - grain) * 0.22 + seam * 0.1)
      } else if (kind === 'slate_shingle') {
        const rows = 6,
          cols = 5
        const row = Math.floor(v * rows)
        const rv = (v * rows) % 1
        const shift = (row % 2) * 0.5
        const col = Math.floor((u * cols + shift) % cols)
        const cu = (u * cols + shift) % 1
        const id = hash2i(col, row, seed)
        const grain = tileFbm(u, v, 14, 14, 3, seed + 29)
        const vGap = 1 - smooth(0.02, 0.06, Math.min(cu, 1 - cu))
        const hEdge = smooth(0.0, 0.1, rv)
        const shade = lerp(0.2, 0.36, id) + (grain - 0.5) * 0.07
        r = shade * 0.88 * (0.35 + 0.65 * hEdge) * (1 - vGap * 0.6)
        g = shade * 0.95 * (0.35 + 0.65 * hEdge) * (1 - vGap * 0.6)
        b = shade * 1.12 * (0.35 + 0.65 * hEdge) * (1 - vGap * 0.6)
        h = (0.25 + 0.55 * rv + 0.15 * grain) * (1 - vGap * 0.7)
        ro = clamp01(0.72 + grain * 0.16 + vGap * 0.08)
      } else if (kind === 'woven_fabric') {
        const freq = 36
        const wx = Math.sin(u * freq * Math.PI * 2)
        const wy = Math.sin(v * freq * Math.PI * 2)
        const over = Math.sin((u + v) * freq * Math.PI) > 0
        const thread = over ? 0.5 + 0.5 * wx : 0.5 + 0.5 * wy
        const fuzz = tileFbm(u, v, 12, 12, 3, seed + 61)
        const tone = clamp01(0.58 + 0.24 * thread + (fuzz - 0.5) * 0.14)
        r = tone * 0.96
        g = tone * 0.92
        b = tone * 0.85
        h = 0.25 + 0.65 * thread + 0.1 * fuzz
        ro = clamp01(0.8 + (1 - thread) * 0.15)
      } else if (kind === 'painted_metal') {
        const peel = tileFbm(u, v, 24, 24, 2, seed)
        const scratch = smooth(0.78, 0.92, tileFbm(u, v, 6, 48, 3, seed + 89))
        const wear = tileFbm(u, v, 4, 4, 3, seed + 149)
        const base = lerp(0.82, 0.96, wear)
        r = lerp(base, 0.78, scratch * 0.4)
        g = lerp(base, 0.8, scratch * 0.4)
        b = lerp(base, 0.84, scratch * 0.4)
        h = 0.5 + (peel - 0.5) * 0.16 - scratch * 0.18
        ro = clamp01(0.18 + peel * 0.08 + scratch * 0.22)
      } else if (kind === 'snow_ice') {
        const drift = tileFbm(u, v, 4, 6, 4, seed)
        const iceMask = smooth(0.48, 0.64, tileFbm(u, v, 3, 3, 3, seed + 77))
        const sparkle = tileNoise(u, v, 48, 48, seed + 193)
        const snowR = lerp(0.84, 0.97, drift)
        const snowG = lerp(0.88, 0.98, drift)
        const snowB = lerp(0.93, 1.0, drift)
        const iceR = lerp(0.66, 0.8, drift)
        const iceG = lerp(0.8, 0.92, drift)
        const iceB = lerp(0.91, 0.99, drift)
        r = lerp(snowR, iceR, iceMask)
        g = lerp(snowG, iceG, iceMask)
        b = lerp(snowB, iceB, iceMask)
        h = lerp(0.3 + 0.65 * drift, 0.45 + 0.12 * drift, iceMask) + (sparkle - 0.5) * 0.05
        ro = clamp01(lerp(0.84 - sparkle * 0.14, 0.11 + drift * 0.1, iceMask))
      } else if (kind === 'soil_grass') {
        const patch = tileFbm(u, v, 4, 4, 4, seed)
        const blades = tileFbm(u, v, 24, 24, 3, seed + 37)
        const grit = tileNoise(u, v, 32, 32, seed + 113)
        const grass = smooth(0.38, 0.62, patch + (blades - 0.5) * 0.25)
        const soilR = lerp(0.24, 0.39, grit),
          soilG = lerp(0.17, 0.28, grit),
          soilB = lerp(0.1, 0.17, grit)
        const grR = lerp(0.2, 0.36, blades),
          grG = lerp(0.36, 0.56, blades),
          grB = lerp(0.12, 0.22, blades)
        r = lerp(soilR, grR, grass)
        g = lerp(soilG, grG, grass)
        b = lerp(soilB, grB, grass)
        h = lerp(0.25 + 0.35 * grit, 0.45 + 0.5 * blades, grass)
        ro = clamp01(lerp(0.9, 0.74 + (1 - blades) * 0.18, grass))
      }

      height[idx] = h
      const o = idx * 4
      albedo[o] = Math.round(clamp01(r) * 255)
      albedo[o + 1] = Math.round(clamp01(g) * 255)
      albedo[o + 2] = Math.round(clamp01(b) * 255)
      albedo[o + 3] = 255
      const rv8 = Math.round(clamp01(ro) * 255)
      rough[o] = rough[o + 1] = rough[o + 2] = rv8
      rough[o + 3] = 255
    }
  }

  // Strictly tileable Sobel heightfield -> tangent-space normal map.
  const norm = new Uint8Array(n * 4)
  for (let y = 0; y < size; y++) {
    const ym = (y - 1 + size) % size,
      yp = (y + 1) % size
    for (let x = 0; x < size; x++) {
      const xm = (x - 1 + size) % size,
        xp = (x + 1) % size
      const tl = height[ym * size + xm],
        t = height[ym * size + x],
        tr = height[ym * size + xp]
      const l = height[y * size + xm],
        r = height[y * size + xp]
      const bl = height[yp * size + xm],
        b = height[yp * size + x],
        br = height[yp * size + xp]
      const dx = (tr + 2 * r + br - (tl + 2 * l + bl)) * normalStrength
      const dy = (bl + 2 * b + br - (tl + 2 * t + tr)) * normalStrength
      const inv = 1 / Math.hypot(dx, dy, 1)
      const o = (y * size + x) * 4
      norm[o] = Math.round((-dx * inv * 0.5 + 0.5) * 255)
      norm[o + 1] = Math.round((-dy * inv * 0.5 + 0.5) * 255)
      norm[o + 2] = Math.round((inv * 0.5 + 0.5) * 255)
      norm[o + 3] = 255
    }
  }

  const map = makeTexture(albedo, size, true, repeat)
  const normalMap = makeTexture(norm, size, false, repeat)
  const roughnessMap = makeTexture(rough, size, false, repeat)
  return {
    map,
    normalMap,
    roughnessMap,
    dispose() {
      map.dispose()
      normalMap.dispose()
      roughnessMap.dispose()
    },
  }
}

// A moving ellipsoid (or multi-zone body) carries its own roots. X/Y/Z are radii in local units.
export function velvet(
  parent,
  color,
  {
    radii = [1, 1, 1],
    offset = [0, 0, 0],
    count = 18000,
    length = 0.06,
    width = 0.065,
    seed = 31,
    flow = [0, -1, -0.25],
    far = 24,
    mask,
    tipColor = null,
    rimColor = null,
    rimStrength = 0.45,
    zones = null,
  } = {},
) {
  const zoneList = zones?.length
    ? zones
    : [{ radii, offset, count, length, flow, mask, seed, color, tipColor }]
  const totalCount = zoneList.reduce((acc, z) => acc + (z.count ?? count), 0)
  const g = new T.InstancedBufferGeometry()
  const roots = new Float32Array(totalCount * 3),
    comb = new Float32Array(totalCount * 3),
    normal = new Float32Array(totalCount * 3),
    rootCols = new Float32Array(totalCount * 3),
    tipCols = new Float32Array(totalCount * 3)
  const v = new T.Vector3(),
    n = new T.Vector3(),
    t = new T.Vector3(),
    scale = new T.Vector3(),
    off = new T.Vector3(),
    baseC = new T.Color(),
    tipC = new T.Color()
  const defaultBase = new T.Color(color)
  const defaultTip = tipColor != null ? new T.Color(tipColor) : defaultBase.clone()
  let kept = 0,
    maxBound = 0

  for (let zi = 0; zi < zoneList.length; zi++) {
    const z = zoneList[zi]
    const zCount = z.count ?? count
    const zRadii = z.radii ?? radii
    const zOffset = z.offset ?? offset
    const zLength = z.length ?? length
    const zFlow = z.flow ?? flow
    const zMask = z.mask ?? mask
    const random01 = random(z.seed ?? seed + zi * 131)
    baseC.set(z.color ?? defaultBase)
    if (z.tipColor != null) tipC.set(z.tipColor)
    else if (z.color != null && tipColor == null) tipC.copy(baseC)
    else tipC.copy(defaultTip)

    scale.set(...zRadii)
    off.set(...zOffset)
    maxBound = Math.max(maxBound, off.length() + Math.max(...zRadii) + 2 * zLength)

    for (let i = 0; i < zCount; i++) {
      const y = random01() * 2 - 1,
        r = Math.sqrt(1 - y * y),
        a = i * 2.399963
      v.set(Math.cos(a) * r, y, Math.sin(a) * r)
      n.copy(v).divide(scale).normalize()
      v.multiply(scale)
      const coverage = zMask ? T.MathUtils.clamp(zMask(v.x, v.y, v.z), 0, 1) : 1
      if (coverage < 0.01) continue
      t.set(
        zFlow[0] + 0.42 * v.x + 0.24 * Math.sin(17 * v.y + v.z * 6),
        zFlow[1] + 0.21 * random01(),
        zFlow[2] + 0.21 * random01(),
      )
      t.addScaledVector(n, -t.dot(n))
        .normalize()
        .addScaledVector(n, 0.45)
        .multiplyScalar(zLength * coverage * (0.5 + 0.73 * random01()))
      v.add(off)
      v.toArray(roots, kept * 3)
      n.toArray(normal, kept * 3)
      t.toArray(comb, kept * 3)
      rootCols[kept * 3] = baseC.r
      rootCols[kept * 3 + 1] = baseC.g
      rootCols[kept * 3 + 2] = baseC.b
      tipCols[kept * 3] = tipC.r
      tipCols[kept * 3 + 1] = tipC.g
      tipCols[kept * 3 + 2] = tipC.b
      kept++
    }
  }

  // Smoothly tapered 7-vertex fur strand for crisp close-ups.
  g.setAttribute(
    'position',
    new T.Float32BufferAttribute(
      [-1, 0, 0, 1, 0, 0, -0.72, 0.36, 0, 0.72, 0.36, 0, -0.34, 0.74, 0, 0.34, 0.74, 0, 0, 1, 0],
      3,
    ),
  )
  g.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4, 4, 5, 6])
  for (const [name, array] of Object.entries({
    root: roots,
    comb,
    normal,
    rootColor: rootCols,
    tipTint: tipCols,
  }))
    g.setAttribute(name, new T.InstancedBufferAttribute(array, 3))
  g.boundingSphere = new T.Sphere(new T.Vector3(), maxBound)
  g.instanceCount = kept

  const m = new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.91, side: T.DoubleSide })
  const wind = { value: new T.Vector2() },
    detail = { value: 1 },
    bladeWidth = { value: width },
    rimCol = { value: new T.Color(rimColor ?? '#ffe9c4') },
    rimAmt = { value: rimStrength }
  m.customProgramCacheKey = () => 'velvet-fur-v2'
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { wind, detail, bladeWidth, rimCol, rimAmt })
    const vars =
      'varying float tip;varying float variation;varying vec3 fiber;varying vec3 strandCol;varying vec3 surfNorm;\n'
    s.vertexShader =
      vars +
      'attribute vec3 root,comb,rootColor,tipTint;uniform vec2 wind;uniform float detail,bladeWidth;\n' +
      s.vertexShader.replace(
        '#include <begin_vertex>',
        `
      tip=position.y;
      variation=fract(dot(root,vec3(401.,181.,593.)));
      strandCol=mix(rootColor,tipTint,smoothstep(.15,.95,tip));
      vec3 view=normalize(-(modelViewMatrix*vec4(root,1.)).xyz*mat3(modelViewMatrix));
      vec3 growth=comb+length(comb)*((1.-tip)*normal*.62+wind.y*vec3(.16*sin(wind.x*9.+root.y*12.),0.,-.44)*tip);
      fiber=normalize(normalMatrix*growth);
      surfNorm=normalize(normalMatrix*normal);
      vec3 side=normalize(cross(view,growth)+vec3(.000001));
      float taper=1.-.42*tip*tip;
      vec3 transformed=root+detail*(growth*tip+side*position.x*length(comb)*bladeWidth*taper);`,
      )
    s.fragmentShader =
      vars +
      'uniform vec3 rimCol;uniform float rimAmt;\n' +
      s.fragmentShader
        .replace(
          '#include <color_fragment>',
          '#include <color_fragment>\ndiffuseColor.rgb*=strandCol;',
        )
        .replace(
          '#include <normal_fragment_begin>',
          '#include <normal_fragment_begin>\nnormal*=faceDirection;',
        )
        .replace(
          '#include <opaque_fragment>',
          `
        vec3 viewDir=normalize(vViewPosition);
        float highlight=1.-abs(dot(fiber,viewDir));
        float rim=pow(1.-clamp(abs(dot(surfNorm,viewDir)),0.,1.),2.8);
        outgoingLight*=.76+.28*tip+.2*variation;
        outgoingLight+=tip*pow(highlight,5.)*(.24*diffuseColor.rgb+vec3(.04,.03,.01));
        outgoingLight+=rim*rimAmt*(.35+.65*tip)*(diffuseColor.rgb*.55+rimCol*.45);
        #if NUM_DIR_LIGHTS > 0
          float backScatter=pow(clamp(dot(viewDir,-directionalLights[0].direction),0.,1.),3.);
          outgoingLight+=backScatter*rim*rimAmt*.65*(diffuseColor.rgb*.5+rimCol*.5);
        #endif
        #include <opaque_fragment>`,
        )
  }
  const mesh = new T.Mesh(g, m)
  mesh.receiveShadow = true
  mesh.onBeforeRender = (_renderer, _scene, camera) => {
    const d =
      v.setFromMatrixPosition(mesh.matrixWorld).distanceTo(camera.position) /
      mesh.matrixWorld.getMaxScaleOnAxis()
    detail.value = 1 - T.MathUtils.smoothstep(d, far * 0.36, far)
    g.instanceCount = Math.floor(kept * detail.value)
  }
  parent.add(mesh)
  return {
    mesh,
    update: (seconds, speed) => wind.value.set(seconds, speed),
    dispose() {
      mesh.removeFromParent()
      m.dispose()
      g.dispose()
    },
  }
}
