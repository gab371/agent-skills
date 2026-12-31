import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { finish, velvet, random } from './studio/finish.js'

// Static parts of each joint share one draw per finish.
function builder(group, look) {
  const batches = new Map()
  function put(geometry, material, [x, y, z], rotation = [0, 0, 0]) {
    const g = geometry.index ? geometry.toNonIndexed() : geometry
    g.applyMatrix4(new T.Matrix4().makeRotationFromEuler(new T.Euler(...rotation))).translate(x, y, z)
    if (!batches.has(material)) batches.set(material, [])
    batches.get(material).push(g)
  }
  const n = look.flat ? 10 : 32
  return {
    ball: (m, p, [x, y, z], r) => put(new T.SphereGeometry(1, n, n / 2).scale(x, y, z), m, p, r),
    box: (m, p, d, b = 0.04, r) => put(new RoundedBoxGeometry(...d, look.flat ? 1 : 3, b), m, p, r),
    ring: (m, p, r, w, a) => put(new T.TorusGeometry(r, w, look.flat ? 5 : 10, n), m, p, a),
    cord: (m, points, w) =>
      put(
        new T.TubeGeometry(new T.CatmullRomCurve3(points.map((p) => new T.Vector3(...p))), 24, w, 8),
        m,
        [0, 0, 0],
      ),
    bake(shadow = true) {
      for (const [m, parts] of batches) {
        const mesh = new T.Mesh(mergeGeometries(parts), m)
        mesh.castShadow = mesh.receiveShadow = shadow
        group.add(mesh)
        for (const g of parts) g.dispose()
      }
      batches.clear()
    },
  }
}

export function airmail(scene, look, seed) {
  const rand = random(seed),
    sides = [-1, 1],
    plane = new T.Group(),
    head = new T.Group(),
    rotor = new T.Group()
  scene.add(plane)
  plane.add(head, rotor)
  const paint = finish(look, 'enamel', look.main),
    stripe = finish(look, 'enamel', look.accent),
    ivory = finish(look, 'ceramic', look.paper),
    gold = finish(look, 'brass', '#ffb751'),
    boot = finish(look, 'rubber', look.ink),
    wool = finish(look, 'linen', look.accent),
    wood = finish(look, 'timber', '#995032'),
    eye = finish(look, 'glass', '#190f22'),
    blue = finish(look, 'glass', '#224962'),
    shine = finish(look, 'light', '#fff2ce'),
    ginger = finish(look, 'fur', '#de7628'),
    cream = finish(look, 'fur', '#ffdf9d'),
    blush = finish(look, 'linen', '#e97b63')
  const body = builder(plane, look)
  body.ball(paint, [0, 0, -0.38], [0.67, 0.63, 1.88])
  body.ring(gold, [0, 0.48, 0.02], 0.48, 0.047, [Math.PI / 2, 0, 0])
  body.ball(boot, [0, 0.52, 0.02], [0.48, 0.1, 0.48])
  body.box(paint, [0, -0.06, 0.18], [5.85, 0.16, 0.94], 0.08)
  body.box(paint, [0, 0.05, -2], [2.02, 0.115, 0.63], 0.055)
  body.ball(stripe, [0, 0.38, -1.97], [0.09, 0.61, 0.39], [-0.32, 0, 0])
  body.ring(boot, [0, 0, 1.04], 0.47, 0.119)
  body.ring(gold, [0, 0, 1.13], 0.5, 0.042)
  body.ring(ivory, [0, 0, 0.87], 0.498, 0.061)
  for (let j = 0; j < 12; j++) {
    const a = (j * Math.PI) / 6
    body.ball(gold, [0.466 * Math.sin(a), 0.466 * Math.cos(a), 1.16], [0.025, 0.025, 0.028])
  }
  for (const s of sides) {
    body.box(stripe, [s * 2.74, -0.055, 0.18], [0.41, 0.17, 0.95], 0.08)
    body.box(ivory, [s * 2.43, -0.055, 0.18], [0.11, 0.174, 0.95], 0.046)
    body.box(gold, [s * 1.57, -0.044, 0.62], [1.87, 0.081, 0.088], 0.04)
    body.ball(shine, [s * 2.94, -0.025, 0.29], [0.068, 0.07, 0.105])
    body.cord(
      gold,
      [
        [s * 0.37, -0.29, 0.5],
        [s * 0.52, -0.6, 0.52],
        [s * 0.69, -0.85, 0.52],
      ],
      0.05,
    )
    body.ring(boot, [s * 0.67, -0.83, 0.52], 0.225, 0.103, [0, Math.PI / 2, 0])
    body.ball(gold, [s * 0.67, -0.83, 0.52], [0.117, 0.172, 0.172])
    body.ball(stripe, [s * 0.76, -0.83, 0.52], [0.049, 0.092, 0.092])
    body.cord(
      boot,
      [
        [s * 0.97, 0.03, 0.14],
        [s * 0.62, 0.37, -0.08],
        [s * 0.38, 0.54, -0.18],
      ],
      0.03,
    )
    body.ball(ginger, [s * 0.41, 0.589, 0.355], [0.145, 0.12, 0.127])
    for (let i = -1; i <= 1; i++) body.ball(cream, [s * 0.41 + i * 0.061, 0.57, 0.449], [0.042, 0.065, 0.043])
    for (let i = 0; i < 4; i++)
      body.box(gold, [s * 0.647, 0.09, 0.46 - i * 0.128], [0.048, 0.19, 0.057], 0.021, [0.28, 0, 0])
  }
  body.ball(boot, [0, 0.6, 0], [0.44, 0.38, 0.425])
  body.ring(wool, [0, 0.765, 0.04], 0.434, 0.113, [1.46, 0, 0])
  body.cord(
    wool,
    [
      [0.33, 0.77, 0.04],
      [0.66, 0.89, -0.39],
      [0.93, 0.83, -0.96],
      [0.99, 1.18, -1.57],
      [1.16, 1.1, -1.92],
    ],
    0.108,
  )
  body.bake()
  const prop = builder(rotor, look)
  rotor.position.z = 1.58
  for (const s of sides) {
    prop.ball(wood, [0, s * 0.61, 0], [0.13, 0.55, 0.055])
    prop.ball(ivory, [0, s * 0.984, 0], [0.097, 0.049, 0.049])
    prop.ball(stripe, [0, s * 1.08, 0], [0.08, 0.106, 0.046])
  }
  prop.ball(stripe, [0, 0, 0], [0.211, 0.211, 0.23])
  prop.ring(gold, [0, 0, 0.02], 0.207, 0.023)
  prop.ball(gold, [0, 0, 0.216], [0.075, 0.075, 0.04])
  prop.bake()

  const face = builder(head, look),
    hair = []
  head.position.set(0, 1.286, 0.077)
  function fluff(material, at, radii, length, count) {
    face.ball(material, at, radii)
    if (look.flat || look.cel) return
    const joint = new T.Group()
    joint.position.set(...at)
    head.add(joint)
    hair.push(velvet(joint, material.color, { radii, count, length, seed, far: 28 }))
  }
  fluff(ginger, [0, 0, 0], [0.75, 0.633, 0.637], 0.082, 38000)
  face.ball(boot, [0, 0.32, -0.089], [0.76, 0.468, 0.657])
  face.ring(wood, [0, 0.42, -0.04], 0.659, 0.066, [1.64, 0, 0])
  face.box(gold, [0, 0.536, 0.534], [0.266, 0.053, 0.064])
  face.cord(
    eye,
    [
      [-0.118, -0.26, 0.698],
      [0, -0.307, 0.707],
      [0.118, -0.26, 0.698],
    ],
    0.013,
  )
  for (const s of sides) {
    fluff(ginger, [s * 0.632, 0.47, -0.054], [0.25, 0.251, 0.17], 0.048, 5000)
    face.ball(boot, [s * 0.654, 0.488, 0.04], [0.183, 0.18, 0.099])
    face.ball(blush, [s * 0.666, 0.496, 0.075], [0.148, 0.137, 0.083])
    const a = [-0.43, s * 0.33, s * 0.18]
    face.ring(wood, [s * 0.262, 0.54, 0.45], 0.226, 0.054, a)
    face.ring(gold, [s * 0.271, 0.561, 0.49], 0.203, 0.028, a)
    face.ball(blue, [s * 0.27, 0.558, 0.488], [0.195, 0.195, 0.076], a)
    face.ball(ivory, [s * 0.27 - 0.048, 0.65, 0.527], [0.066, 0.018, 0.018], a)
    face.ball(eye, [s * 0.308, 0.031, 0.582], [0.123, 0.143, 0.081], [0, s * 0.34, 0])
    face.ball(shine, [s * 0.308 - 0.033, 0.087, 0.657], [0.033, 0.039, 0.021])
    face.ball(ivory, [s * 0.308 + 0.035, -0.018, 0.65], [0.012, 0.015, 0.011])
    face.ball(blush, [s * 0.475, -0.12, 0.489], [0.103, 0.041, 0.036], [0, s * 0.71, 0])
    fluff(cream, [s * 0.134, -0.195, 0.566], [0.202, 0.16, 0.159], 0.035, 4200)
    for (let i = 0; i < 3; i++)
      face.cord(
        boot,
        [
          [s * 0.21, -0.179 - i * 0.041, 0.685],
          [s * 0.44, -0.164 - i * 0.068, 0.667],
          [s * (0.666 - i * 0.038), -0.12 - i * 0.104, 0.58],
        ],
        0.006,
      )
  }
  face.ball(eye, [0, -0.111, 0.719], [0.099, 0.068, 0.048])
  face.bake()

  const sky = builder(scene, look)
  const cloud = new T.MeshLambertMaterial({
    color: look.cel ? '#fffbeb' : '#f4f8ff',
    emissive: look.mist,
    emissiveIntensity: 0.32,
    flatShading: look.flat,
  })
  const hill = finish(look, 'paper', look.leaf)
  for (let i = 0; i < 24; i++) {
    const x = rand() * 60 - 30,
      z = -6 - rand() * 24,
      y = rand() * 11 - 6,
      r = 0.7 + rand() * 2.6
    for (let j = -1; j <= 1; j++)
      sky.ball(
        cloud,
        [x + r * j * 0.72, y - Math.abs(j) * r * 0.26, z],
        [r * 0.84, r * (j ? 0.43 : 0.78), r * 0.72],
      )
  }
  for (let i = 0; i < 24; i++)
    sky.ball(hill, [rand() * 46 - 23, rand() * 2 - 10, rand() * 26 - 21], [3, rand() * 5 + 2, 3])
  sky.bake(false)
  return (t) => {
    plane.position.y = 0.11 * Math.sin(1.7 * t)
    plane.rotation.z = 0.072 * Math.cos(t)
    rotor.rotation.z = 0.82 + t * 10
    head.rotation.y = 0.22 * Math.cos(t * 0.83)
    for (const h of hair) h.update(t, 0.6)
  }
}
