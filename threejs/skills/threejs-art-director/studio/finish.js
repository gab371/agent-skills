import * as T from 'three'

const recipes = {
  enamel: [0.24, 0.19, 0.9],
  brass: [0.25, 0.82, 0.28],
  ceramic: [0.21, 0, 0.68],
  rubber: [0.83, 0, 0],
  leaf: [0.67, 0, 0.09],
  linen: [0.89, 0, 0],
  timber: [0.54, 0, 0.12],
  fur: [0.93, 0, 0],
  glass: [0.085, 0.34, 1],
  light: [0.28, 0, 0.12],
  paper: [0.76, 0, 0],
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

// A moving ellipsoid carries its own roots. X/Y/Z are radii in local units.
export function velvet(
  parent,
  color,
  { radii = [1, 1, 1], count = 18000, length = 0.06, seed = 31, flow = [0, -1, -0.25], far = 24, mask } = {},
) {
  const random01 = random(seed),
    g = new T.InstancedBufferGeometry()
  const roots = new Float32Array(count * 3),
    comb = new Float32Array(count * 3),
    normal = new Float32Array(count * 3)
  const v = new T.Vector3(),
    n = new T.Vector3(),
    t = new T.Vector3(),
    scale = new T.Vector3(...radii)
  let kept = 0
  for (let i = 0; i < count; i++) {
    const y = random01() * 2 - 1,
      r = Math.sqrt(1 - y * y),
      a = i * 2.399963
    v.set(Math.cos(a) * r, y, Math.sin(a) * r)
    n.copy(v).divide(scale).normalize()
    v.multiply(scale)
    const coverage = mask ? T.MathUtils.clamp(mask(v.x, v.y, v.z), 0, 1) : 1
    t.set(
      flow[0] + 0.42 * v.x + 0.24 * Math.sin(17 * v.y + v.z * 6),
      flow[1] + 0.21 * random01(),
      flow[2] + 0.21 * random01(),
    )
    t.addScaledVector(n, -t.dot(n))
      .normalize()
      .addScaledVector(n, 0.45)
      .multiplyScalar(length * coverage * (0.5 + 0.73 * random01()))
    if (coverage < 0.01) continue
    v.toArray(roots, kept * 3)
    n.toArray(normal, kept * 3)
    t.toArray(comb, kept * 3)
    kept++
  }
  g.setAttribute(
    'position',
    new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, -0.61, 0.55, 0, 0.61, 0.55, 0, 0, 1, 0], 3),
  )
  g.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4])
  for (const [name, array] of Object.entries({ root: roots, comb, normal }))
    g.setAttribute(name, new T.InstancedBufferAttribute(array, 3))
  g.boundingSphere = new T.Sphere(new T.Vector3(), Math.max(...radii) + 2 * length)
  g.instanceCount = kept
  const m = new T.MeshStandardMaterial({ color, roughness: 0.91, side: T.DoubleSide })
  const wind = { value: new T.Vector2() },
    detail = { value: 1 }
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { wind, detail })
    const vars = 'varying float tip;varying float variation;varying vec3 fiber;\n'
    s.vertexShader =
      vars +
      'attribute vec3 root,comb;uniform vec2 wind;uniform float detail;\n' +
      s.vertexShader.replace(
        '#include <begin_vertex>',
        `
      tip=position.y;
      variation=fract(dot(root,vec3(401.,181.,593.)));
      vec3 view=normalize(-(modelViewMatrix*vec4(root,1.)).xyz*mat3(modelViewMatrix));
      vec3 growth=comb+length(comb)*((1.-tip)*normal*.62+wind.y*vec3(.16*sin(wind.x*9.+root.y*12.),0.,-.44)*tip);
      fiber=normalize(normalMatrix*growth);
      vec3 side=normalize(cross(view,growth)+vec3(.000001));
      vec3 transformed=root+detail*(growth*tip+side*position.x*length(comb)*.065);`,
      )
    s.fragmentShader =
      vars +
      s.fragmentShader
        .replace(
          '#include <normal_fragment_begin>',
          '#include <normal_fragment_begin>\nnormal*=faceDirection;',
        )
        .replace(
          '#include <opaque_fragment>',
          `
        float highlight=1.-abs(dot(fiber,normalize(vViewPosition)));
        outgoingLight*=.77+.27*tip+.22*variation;
        outgoingLight+=tip*pow(highlight,5.)*(.24*diffuseColor.rgb+vec3(.04,.03,.01));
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
