import * as T from 'three'
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js'

const header = `
varying vec2 p;
uniform sampler2D image,zMap,light;
uniform vec2 pixel,frustum,projection;
uniform float ao,glow,focus,lens,cel,saturation,unit;
const mat2 spiral=mat2(-.73737,.67549,-.67549,-.73737);
float depth(vec2 at){
  float n=frustum.x,f=frustum.y;
  return n*f/(f-texture2D(zMap,at).r*(f-n));
}`
// Opposing samples suppress gradients on sloping ground. Reject remote
// silhouettes instead of drawing dark halos on the sky behind them.
const gather =
  header +
  `
float tap(vec2 du,float d,float r){
  float h=(d-depth(p+du))/r;
  return clamp(h-.06,-1.,1.)*(1.-smoothstep(1.3,4.,abs(h)));
}
void main(){
  float d=depth(p),occ=0.;
  vec2 axis=vec2(.95,.312);
  for(int i=0;i<8;i++){
    float r=unit*(.027+.007*float(i*i));
    vec2 du=axis*r*projection/d;
    occ+=max(0.,tap(du,d,r)+tap(-du,d,r));
    axis=spiral*axis;
  }
  vec3 c=texture2D(image,p).rgb;
  float peak=max(max(c.r,c.g),c.b);
  gl_FragColor=vec4(min(c,vec3(7.))*smoothstep(1.55,3.1,peak),min(.56,occ*.104));
}`
const grade =
  header +
  `
void main(){
  float d=depth(p);
  float radius=lens*smoothstep(.04,.98,(d-focus)/max(focus,unit));
  vec3 c=texture2D(image,p).rgb;
  float weight=1.;
  vec2 axis=vec2(.87,.49);
  vec4 bounce=texture2D(light,p)*2.;
  float edge=0.;
  for(int i=0;i<16;i++){
    float f=(float(i)+.5)/16.;
    if(radius>pixel.y*.5){
      vec2 q=p+axis*sqrt(f)*radius*pixel/pixel.y;
      float nearLimit=max(focus,min(d*.73,focus*2.1));
      float accept=smoothstep(nearLimit,nearLimit*1.1,depth(q));
      c+=texture2D(image,q).rgb*accept;
      weight+=accept;
    }
    bounce.rgb+=texture2D(light,p+axis*pixel*(2.+f*10.),1.35).rgb;
    if(i<6){
      vec2 s=p+axis*pixel*1.7;
      bounce.a+=texture2D(light,s).a;
      if(cel>.5)edge=max(edge,abs(depth(s)-d)/d);
    }
    axis=spiral*axis;
  }
  c/=weight;
  c*=1.-ao*vec3(1.04,.99,.85)*bounce.a/8.*(1.-smoothstep(10.,20.,d/unit));
  c+=bounce.rgb*(glow/18.);
  if(cel>.5){
    float y=max(.001,dot(c,vec3(.2126,.7152,.0722)));
    c*=mix(1.,(floor(y*5.+.45)+.25)/(5.*y),.66);
    c=mix(c,vec3(.018,.011,.037),smoothstep(.022,.043,edge));
  }
  c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,saturation);
  c*=1.-.64*dot(p-.5,p-.5);
  gl_FragColor=vec4(max(vec3(0.),c),1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`

// Final pass owns the display transform. Never put OutputPass after this.
export function createLens(renderer, look, { unit = 1, samples = 4 } = {}) {
  const hdr = new T.WebGLRenderTarget(1, 1, {
    type: T.HalfFloatType,
    samples,
    depthTexture: new T.DepthTexture(1, 1),
  })
  const indirect = new T.WebGLRenderTarget(1, 1, { type: T.HalfFloatType, depthBuffer: false })
  indirect.texture.generateMipmaps = true
  indirect.texture.minFilter = T.LinearMipmapLinearFilter
  const size = new T.Vector2()
  const uniforms = Object.fromEntries(
    Object.entries({
      image: hdr.texture,
      zMap: hdr.depthTexture,
      light: indirect.texture,
      unit,
      ao: look.ao,
      glow: look.glow,
      saturation: look.saturation,
      cel: +look.cel,
      pixel: new T.Vector2(),
      frustum: new T.Vector2(),
      projection: new T.Vector2(),
      focus: 0,
      lens: look.lens,
    }).map(([key, value]) => [key, { value }]),
  )
  const pass = (fragmentShader) =>
    new T.ShaderMaterial({
      uniforms,
      vertexShader: 'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader,
      depthTest: false,
      depthWrite: false,
    })
  const pre = pass(gather),
    post = pass(grade),
    quad = new FullScreenQuad(pre)
  const metrics = { drawCalls: 0, triangles: 0 }
  let compiled
  return {
    metrics,
    render(scene, camera, focus = Infinity) {
      if (!camera.isPerspectiveCamera) throw new Error('Use a perspective camera with standard depth')
      const { x: w, y: h } = renderer.getDrawingBufferSize(size)
      hdr.setSize(w, h)
      indirect.setSize(Math.ceil(w / 2), Math.ceil(h / 2))
      uniforms.frustum.value.set(camera.near, camera.far)
      uniforms.projection.value.set(
        camera.projectionMatrix.elements[0] * 0.5,
        camera.projectionMatrix.elements[5] * 0.5,
      )
      uniforms.focus.value = Math.min(camera.far, Math.max(camera.near, focus))
      uniforms.pixel.value.set(1 / w, 1 / h)
      const previous = renderer.getRenderTarget(),
        info = renderer.info,
        reset = info.autoReset
      try {
        renderer.setRenderTarget(hdr)
        if (compiled !== scene) {
          renderer.compile(scene, camera)
          compiled = scene
        }
        info.autoReset = true
        renderer.render(scene, camera)
        metrics.drawCalls = info.render.calls
        metrics.triangles = info.render.triangles
        info.autoReset = false
        renderer.setRenderTarget(indirect)
        quad.material = pre
        quad.render(renderer)
        renderer.setRenderTarget(previous)
        quad.material = post
        quad.render(renderer)
      } finally {
        info.autoReset = reset
        renderer.setRenderTarget(previous)
      }
    },
    dispose() {
      pre.dispose()
      post.dispose()
      quad.dispose()
      hdr.dispose()
      indirect.dispose()
      compiled = null
    },
  }
}
