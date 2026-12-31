import * as T from 'three'
import { random } from './finish.js'

// The caller owns the simulation clock. Replaying t alone reproduces the field.
export function motes(
  parent,
  { seed = 73, count = 340, span = 14, color = '#ffda78', speed = 0.21, size = 1 } = {},
) {
  const rand = random(seed),
    positions = new Float32Array(count * 3)
  for (let i = 0; i < positions.length; i++) positions[i] = rand()
  const g = new T.BufferGeometry()
  g.setAttribute('position', new T.BufferAttribute(positions, 3))
  const m = new T.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: T.AdditiveBlending,
    uniforms: {
      t: { value: 0 },
      tint: { value: new T.Color(color) },
      size: { value: size },
      span: { value: span },
      speed: { value: speed },
    },
    vertexShader: `uniform float t,size,span,speed;varying float hue;
      void main(){
        float a=position.z*97.+t;
        vec3 q=(position-.5)*span;
        float y=fract(position.y+speed*t/span);
        q.y=(y-.12)*span*.52;
        q.xz+=vec2(cos(a*.41),sin(a*.61))*.35;
        vec4 e=modelViewMatrix*vec4(q,1.);
        hue=sin(y*3.14159)*(.55+.42*cos(a*1.6))*smoothstep(1.3,3.,-e.z);
        gl_Position=projectionMatrix*e;
        gl_PointSize=clamp(size*(44.+position.x*54.)/max(1.,-e.z),2.,28.);
      }`,
    fragmentShader: `uniform vec3 tint;varying float hue;
      void main(){
        vec2 d=gl_PointCoord-.5;
        gl_FragColor=vec4(tint,hue*(2.4*exp(-66.*dot(d,d))+.27*exp(-19.*dot(d,d))));
        #include <colorspace_fragment>
      }`,
  })
  const mesh = new T.Points(g, m)
  mesh.frustumCulled = false
  parent.add(mesh)
  return {
    mesh,
    update: (t) => {
      m.uniforms.t.value = t
    },
    dispose() {
      mesh.removeFromParent()
      g.dispose()
      m.dispose()
    },
  }
}

export function chase(
  camera,
  { distance = 6, rise = 2.4, lead = 6, targetHeight = 1, fov = 47, response = 10 } = {},
) {
  const eye = new T.Vector3(),
    target = new T.Vector3(),
    aim = new T.Vector3()
  let first = true
  // Positive yaw turns the forward direction (-Z) toward +X. Ignore chassis roll.
  return (pos, yaw, speed01, dt, cut = false) => {
    const k = first || cut ? 1 : 1 - Math.exp(-dt * response)
    first = false
    const x = Math.sin(yaw),
      z = -Math.cos(yaw)
    camera.position.lerp(eye.set(pos.x - x * distance, pos.y + rise, pos.z - z * distance), k)
    aim.lerp(target.set(pos.x + x * lead, pos.y + targetHeight, pos.z + z * lead), k)
    camera.lookAt(aim)
    camera.fov += (fov + 5 * T.MathUtils.clamp(speed01, 0, 1) - camera.fov) * k
    camera.updateProjectionMatrix()
  }
}
