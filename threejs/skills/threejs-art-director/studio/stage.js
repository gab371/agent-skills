import * as T from 'three'
import { createLens } from './lens.js'

// High-dynamic-range procedural IBL: physical sky/horizon for photoreal,
// crisp studio softboxes + warm bounce for stylized looks.
function environment(look) {
  const w = 512,
    h = 256,
    data = new Uint16Array(w * h * 4)
  const top = new T.Color(look.sky),
    mist = new T.Color(look.mist),
    floor = new T.Color(look.ground),
    key = new T.Color(look.sun),
    rim = new T.Color(look.rim),
    c = new T.Color(),
    panel = new T.Color()
  const sunDir = new T.Vector3(0.45, 0.34, -0.82).normalize()
  const dir = new T.Vector3()
  for (let y = 0, i = 0; y < h; y++) {
    const v = y / h
    const theta = (1 - v) * Math.PI
    const sinT = Math.sin(theta),
      cosT = Math.cos(theta)
    for (let x = 0; x < w; x++) {
      const u = x / w
      if (look.photoreal) {
        const phi = u * Math.PI * 2
        dir.set(sinT * Math.cos(phi), cosT, sinT * Math.sin(phi))
        if (dir.y >= 0) {
          // Physical Rayleigh/Mie horizon-to-zenith gradient + subtle cloud bands.
          const horizon = Math.pow(1 - dir.y, 3.2)
          c.copy(top).multiplyScalar(1.15).lerp(mist, horizon * 0.92)
          const clouds =
            0.5 +
            0.5 *
              Math.sin(phi * 3 + dir.y * 5) *
              Math.cos(phi * 5 - dir.y * 9) *
              T.MathUtils.smoothstep(dir.y, 0.05, 0.45)
          c.lerp(mist, clouds * 0.16)
          // Crisp HDR sun disc + Mie corona for realistic lacquer/ice/metal speculars.
          const sunDot = Math.max(0, dir.dot(sunDir))
          const corona = Math.pow(sunDot, 28) * 2.4
          const disc = Math.pow(sunDot, 640) * 18.0
          c.add(panel.copy(key).multiplyScalar(corona + disc))
        } else {
          // Ground bounce with horizon blend so curved chrome/lacquer reads naturally.
          const gFade = T.MathUtils.smoothstep(-dir.y, 0, 0.35)
          c.copy(mist).multiplyScalar(0.72).lerp(panel.copy(floor).multiplyScalar(0.45), gFade)
        }
      } else {
        const panes = (u * 5) % 1
        c.copy(floor)
          .lerp(top, T.MathUtils.smoothstep(v, 0.32, 0.66))
          .multiplyScalar(0.58)
        // Crisp studio softbox windows with high HDR peak for brass, varnished wood, and wet stone.
        if (
          v > 0.54 &&
          v < 0.82 &&
          panes > 0.09 &&
          panes < 0.91 &&
          Math.abs(panes - 0.5) > 0.016 &&
          Math.abs(v - 0.7) > 0.008
        ) {
          const strength = 1.45 + 6.2 * Math.sin(2 * Math.PI * u) ** 4
          c.add(panel.copy(key).multiplyScalar(strength))
        }
        // Overhead skylight + crisp specular horizon strip.
        if (v > 0.87) c.add(panel.copy(key).multiplyScalar(2.2))
        if (Math.abs(v - 0.46) < 0.012) c.add(panel.copy(rim).multiplyScalar(2.6))
      }
      for (const f of [c.r, c.g, c.b, 1]) data[i++] = T.DataUtils.toHalfFloat(f)
    }
  }
  const map = new T.DataTexture(data, w, h, T.RGBAFormat, T.HalfFloatType)
  map.mapping = T.EquirectangularReflectionMapping
  map.magFilter = map.minFilter = T.LinearFilter
  map.needsUpdate = true
  return map
}

// Attach once to a fresh scene. No RAF, resize, camera or canvas ownership.
export function stage(renderer, scene, look, { unit = 1, span = 12, quality = 'high', envIntensity = 0.28 } = {}) {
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
  scene.environmentIntensity = envIntensity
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
      uniforms: {
        top: { value: new T.Color(look.sky) },
        bottom: { value: new T.Color(look.mist) },
        sunCol: { value: new T.Color(look.sun) },
        photoreal: { value: look.photoreal ? 1 : 0 },
      },
      vertexShader: `varying vec3 ray;void main(){ray=position;
      gl_Position=(projectionMatrix*vec4(mat3(viewMatrix)*position,1.)).xyww;}`,
      fragmentShader: `uniform vec3 top,bottom,sunCol;uniform float photoreal;varying vec3 ray;void main(){
      vec3 d=normalize(ray);
      vec3 sunDir=normalize(vec3(.45,photoreal>.5?.34:.26,-1.));
      float sd=max(0.,dot(d,sunDir));
      vec3 col=photoreal>.5
        ?mix(top,bottom,pow(1.-clamp(d.y,0.,1.),2.8))
        :mix(bottom,top,smoothstep(-.51,.12,d.y));
      vec3 sunGlow=photoreal>.5
        ?sunCol*(pow(sd,24.)*.55+pow(sd,420.)*3.5)
        :pow(sd,24.)*vec3(1.2,.78,.26);
      gl_FragColor=vec4(col+sunGlow,1.);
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
