import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { direction, looks } from './studio/looks.js'
import { stage } from './studio/stage.js'
import { motes } from './studio/motion.js'
import { airmail } from './airmail.js'
import config from './art.json'

const url = new URL(location.href)
const style = url.searchParams.get('look') || config.look
const look = direction(style, style === config.look ? config.custom : {})
const select = document.querySelector('select')
for (const [id, p] of Object.entries(looks)) select.add(new Option(p.title, id, false, id === style))
select.onchange = () => {
  url.searchParams.set('look', select.value)
  location.href = url
}
const fixed = url.searchParams.has('still')
if (fixed) document.querySelector('nav').remove()
const scene = new T.Scene(),
  camera = new T.PerspectiveCamera(look.fov, 1, 0.08, 100)
const renderer = new T.WebGLRenderer({ canvas: document.querySelector('canvas'), antialias: true })
const rig = stage(renderer, scene, look, {
  quality: config.quality,
  span: 9,
  envIntensity: look.photoreal ? 0.62 : 0.28,
})
const dust = motes(scene, { seed: config.seed, span: 13, color: look.paper })
const model = url.searchParams.has('model')
async function turntable() {
  const { scene: asset } = await new GLTFLoader().loadAsync(`${import.meta.env.BASE_URL}hero.glb`)
  const box = new T.Box3().setFromObject(asset, true)
  const size = box.getSize(new T.Vector3())
  const k = 3.14 / Math.max(size.x, size.y, size.z)
  asset.scale.setScalar(k)
  asset.position.copy(box.getCenter(new T.Vector3())).multiplyScalar(-k)
  asset.traverse((o) => {
    if (o.isMesh) o.castShadow = o.receiveShadow = true
  })
  const pivot = new T.Group()
  pivot.add(asset)
  pivot.position.y = 0.48
  const ground = new T.Mesh(new T.PlaneGeometry(100, 100), new T.MeshStandardMaterial({ color: look.paper }))
  ground.position.y = 0.48 - (size.y * k) / 2
  ground.rotation.x = -Math.PI / 2
  ground.receiveShadow = true
  scene.add(pivot, ground)
  return (t) => {
    pivot.rotation.y = t * 0.38
  }
}
const target = new T.Vector3(0, 0.48, 0)
function resize() {
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5))
  renderer.setSize(innerWidth, innerHeight, false)
  camera.aspect = innerWidth / innerHeight
  camera.updateProjectionMatrix()
  camera.position
    .set(0.56, 0.235, 0.89)
    .setLength(Math.max(2.39, 3.32 / camera.aspect) / Math.tan(T.MathUtils.degToRad(camera.fov / 2)))
    .add(target)
  camera.lookAt(target)
}
resize()
addEventListener('resize', resize)
let t = 0,
  previous = 0,
  paused = fixed
if (!fixed)
  document.querySelector('button').onclick = (e) => {
    paused = !paused
    e.target.textContent = paused ? 'Play' : 'Pause'
  }
function frame(ms) {
  if (!paused) t += Math.min(0.05, (ms - previous) / 1000)
  previous = ms
  animate(t)
  dust.update(t)
  rig.render(camera, camera.position.distanceTo(target) + 1.6)
  requestAnimationFrame(frame)
}
let animate
async function start() {
  animate = model ? await turntable() : airmail(scene, look, config.seed)
  window.__gameDebug__ = Object.freeze({ getMetrics: () => ({ ...rig.metrics, style, hdr: rig.hdr }) })
  frame(0)
}
start().catch((error) => {
  document.body.textContent = error.message
  throw error
})
