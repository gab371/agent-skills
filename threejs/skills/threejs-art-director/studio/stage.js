import * as T from 'three'
import { createLens } from './lens.js'

// A warm floor and large softboxes, independent of the visible sky.
function environment(look) {
  const w = 256,
    h = 128,
    data = new Uint16Array(w * h * 4)
  const top = new T.Color(look.sky),
    floor = new T.Color(look.ground),
    key = new T.Color(look.sun),
    c = new T.Color(),
    panel = new T.Color()
  for (let y = 0, i = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const u = x / w,
        v = y / h,
        panes = (u * 5) % 1
      c.copy(floor)
        .lerp(top, T.MathUtils.smoothstep(v, 0.32, 0.66))
        .multiplyScalar(0.55)
      if (
        v > 0.55 &&
        v < 0.8 &&
        panes > 0.1 &&
        panes < 0.92 &&
        Math.abs(panes - 0.5) > 0.018 &&
        Math.abs(v - 0.71) > 0.009
      )
        c.add(panel.copy(key).multiplyScalar(1.1 + 4 * Math.sin(2 * Math.PI * u) ** 4))
      if (v > 0.88) c.add(panel.copy(key).multiplyScalar(1.6))
      if (Math.abs(v - 0.4) < 0.01) c.add(panel.copy(key).multiplyScalar(2))
      for (const f of [c.r, c.g, c.b, 1]) data[i++] = T.DataUtils.toHalfFloat(f)
    }
  const map = new T.DataTexture(data, w, h, T.RGBAFormat, T.HalfFloatType)
  map.mapping = T.EquirectangularReflectionMapping
  map.magFilter = map.minFilter = T.LinearFilter
  map.needsUpdate = true
  return map
}

// Attach once to a fresh scene. No RAF, resize, camera or canvas ownership.
export function stage(renderer, scene, look, { unit = 1, span = 12, quality = 'high' } = {}) {
  const before = {
    environment: scene.environment,
    environmentIntensity: scene.environmentIntensity,
    fog: scene.fog,
  }
  const output = { toneMapping: renderer.toneMapping, toneMappingExposure: renderer.toneMappingExposure }
  const shadows = { enabled: renderer.shadowMap.enabled, type: renderer.shadowMap.type }
  renderer.toneMapping = T.ACESFilmicToneMapping
  renderer.toneMappingExposure = look.exposure
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFShadowMap
  const map = environment(look)
  scene.environment = map
  scene.environmentIntensity = 0.42
  scene.fog = new T.Fog(look.mist, span * 1.2, span * 4.5)
  const key = new T.DirectionalLight(look.sun, look.key)
  key.castShadow = true
  const radius = span * 0.66
  Object.assign(key.shadow.camera, {
    left: -radius,
    right: radius,
    top: radius,
    bottom: -radius,
    near: 0.05 * unit,
    far: span * 5,
  })
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.mapSize.setScalar(quality === 'low' ? 1024 : 2048)
  key.shadow.normalBias = span * 0.00085
  key.shadow.bias = -0.00016
  key.shadow.radius = 2
  const rim = new T.DirectionalLight(look.rim, look.edge)
  rim.position.set(3, 3, -6)
  const fill = new T.HemisphereLight(look.sky, look.ground, look.fill)
  const dome = new T.Mesh(
    new T.SphereGeometry(1, 32, 16),
    new T.ShaderMaterial({
      side: T.BackSide,
      depthWrite: false,
      uniforms: { top: { value: new T.Color(look.sky) }, bottom: { value: new T.Color(look.mist) } },
      vertexShader: `varying vec3 ray;void main(){ray=position;
      gl_Position=(projectionMatrix*vec4(mat3(viewMatrix)*position,1.)).xyww;}`,
      fragmentShader: `uniform vec3 top,bottom;varying vec3 ray;void main(){
      vec3 d=normalize(ray);
      float sun=pow(max(0.,dot(d,normalize(vec3(.45,.26,-1.)))),24.);
      vec3 col=mix(bottom,top,smoothstep(-.51,.12,d.y));
      gl_FragColor=vec4(col+sun*vec3(1.2,.78,.26),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
    }),
  )
  dome.frustumCulled = false
  dome.renderOrder = 10
  const rig = [key, key.target, rim, fill, dome]
  scene.add(...rig)
  const lens =
    quality !== 'low' && renderer.extensions.has('EXT_color_buffer_float')
      ? createLens(renderer, look, { unit, samples: quality === 'high' ? 4 : 0 })
      : null
  const metrics = lens?.metrics ?? { drawCalls: 0, triangles: 0 }
  const offset = new T.Vector3(-1, 1.6, 1.05).multiplyScalar(span)
  const follow = (x = 0, y = 0, z = 0) => {
    key.target.position.set(x, y, z)
    key.position.copy(key.target.position).add(offset)
  }
  follow()
  return {
    follow,
    metrics,
    hdr: !!lens,
    render(camera, focus) {
      if (lens) lens.render(scene, camera, focus)
      else {
        renderer.render(scene, camera)
        metrics.drawCalls = renderer.info.render.calls
        metrics.triangles = renderer.info.render.triangles
      }
    },
    dispose() {
      scene.remove(...rig)
      Object.assign(scene, before)
      Object.assign(renderer, output)
      Object.assign(renderer.shadowMap, shadows)
      key.shadow.dispose()
      dome.material.dispose()
      dome.geometry.dispose()
      map.dispose()
      lens?.dispose()
    },
  }
}
