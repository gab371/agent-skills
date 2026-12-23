import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";

export interface StorybookPbrOptions {
  key: string;
  sunDir?: THREE.Vector3;
  sssColor?: THREE.ColorRepresentation;
  sssStrength?: number;
  shadowLift?: number;
  rimStrength?: number;
  rimPower?: number;
  extraCompile?: (shader: THREE.WebGLProgramParametersWithUniforms) => void;
}

const DEFAULT_SUN = new THREE.Vector3(0.52, 0.72, 0.42).normalize();

/**
 * Patches MeshStandardMaterial / MeshPhysicalMaterial with smooth cool shadow lift,
 * backlit foliage/cloth SSS glow, and warm grazing rim while preserving full PBR maps.
 */
export function applyStorybookPbr(
  mat: THREE.MeshStandardMaterial | THREE.MeshPhysicalMaterial,
  opts: StorybookPbrOptions,
): void {
  const sunDir = (opts.sunDir ?? DEFAULT_SUN).clone().normalize();
  mat.customProgramCacheKey = () => opts.key;
  mat.onBeforeCompile = (shader) => {
    opts.extraCompile?.(shader);
    shader.uniforms.uSbSunDir = { value: sunDir };
    shader.uniforms.uSbSssColor = { value: new THREE.Color(opts.sssColor ?? 0x9be04a) };
    shader.uniforms.uSbSssStrength = { value: opts.sssStrength ?? 0.0 };
    shader.uniforms.uSbShadowLift = { value: opts.shadowLift ?? 0.30 };
    shader.uniforms.uSbRimStrength = { value: opts.rimStrength ?? 0.14 };
    shader.uniforms.uSbRimPower = { value: opts.rimPower ?? 3.2 };

    shader.fragmentShader =
      `uniform vec3 uSbSunDir;
       uniform vec3 uSbSssColor;
       uniform float uSbSssStrength;
       uniform float uSbShadowLift;
       uniform float uSbRimStrength;
       uniform float uSbRimPower;\n` +
      shader.fragmentShader.replace(
        "#include <lights_fragment_end>",
        `#include <lights_fragment_end>
        {
          float sbLum = max(reflectedLight.directDiffuse.r, max(reflectedLight.directDiffuse.g, reflectedLight.directDiffuse.b));
          float sbShadow = 1.0 - smoothstep(0.02, 0.34, sbLum);
          reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(0.14, 0.22, 0.38) * sbShadow * uSbShadowLift;

          vec3 sbSunV = normalize((viewMatrix * vec4(uSbSunDir, 0.0)).xyz + vec3(0.0, 1e-5, 0.0));
          float sbBack = pow(max(0.0001, dot(geometryViewDir, -sbSunV)), 3.0);
          float sbWrap = smoothstep(-0.35, 0.85, dot(geometryNormal, sbSunV));
          reflectedLight.directDiffuse += diffuseColor.rgb * uSbSssColor * (sbBack * 0.85 + sbWrap * 0.22) * uSbSssStrength;

          float sbNdv = clamp(dot(geometryNormal, geometryViewDir), 0.0, 1.0);
          float sbRim = pow(max(0.0001, 1.0 - sbNdv), uSbRimPower) * uSbRimStrength * (0.25 + 0.75 * sbWrap);
          reflectedLight.directSpecular += vec3(1.0, 0.88, 0.64) * sbRim;
        }`,
      );
  };
}

/**
 * HalfFloatType MSAA EffectComposer with strict selective HDR bloom (threshold 1.85)
 * and accurate main-scene drawCalls/triangles captured before post passes run.
 */
export function createSelectiveBloomComposer(
  renderer: THREE.WebGLRenderer,
  scene: THREE.Scene,
  camera: THREE.PerspectiveCamera,
  width: number,
  height: number,
) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const hdrTarget = new THREE.WebGLRenderTarget(
    Math.max(1, Math.floor(width * dpr)),
    Math.max(1, Math.floor(height * dpr)),
    { type: THREE.HalfFloatType, samples: renderer.capabilities.isWebGL2 ? 4 : 0 },
  );
  renderer.info.autoReset = false;
  const stats = { drawCalls: 0, triangles: 0 };

  const composer = new EffectComposer(renderer, hdrTarget);
  composer.setPixelRatio(dpr);
  composer.setSize(width, height);

  const renderPass = new RenderPass(scene, camera);
  const origRender = renderPass.render.bind(renderPass);
  renderPass.render = (r, wb, rb, dt, ma) => {
    r.info.reset();
    origRender(r, wb, rb, dt, ma);
    stats.drawCalls = r.info.render.calls;
    stats.triangles = r.info.render.triangles;
  };
  composer.addPass(renderPass);

  const bloom = new UnrealBloomPass(
    new THREE.Vector2(Math.max(1, width), Math.max(1, height)),
    0.20,
    0.26,
    1.85,
  );
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  return {
    composer,
    bloom,
    getStats: () => ({ ...stats }),
    dispose: () => {
      bloom.dispose();
      hdrTarget.dispose();
      composer.dispose();
    },
  };
}

/** Procedural scrolling chevron energy pad shader (for PlaneGeometry rotated x = -PI/2). */
export function createEnergyChevronPadMaterial(): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({
    uniforms: { uTime: { value: 0 } },
    polygonOffset: true,
    polygonOffsetFactor: -2,
    vertexShader: `
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vWorldNorm;
      void main() {
        vUv = uv;
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        vWorldNorm = normalize(mat3(modelMatrix) * normal + vec3(0.0, 1e-5, 0.0));
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform float uTime;
      varying vec2 vUv;
      varying vec3 vWorldPos;
      varying vec3 vWorldNorm;
      void main() {
        vec2 gUv = vUv * vec2(14.0, 34.0);
        vec2 gCell = abs(fract(gUv - 0.5) - 0.5) / max(fwidth(gUv), vec2(0.01));
        float grid = 1.0 - min(min(gCell.x, gCell.y), 1.0);
        vec3 base = mix(vec3(0.045, 0.075, 0.115), vec3(0.09, 0.15, 0.21), grid * 0.48);

        float ex = min(vUv.x, 1.0 - vUv.x);
        float ey = min(vUv.y, 1.0 - vUv.y);
        float inner = smoothstep(0.02, 0.06, ex) * smoothstep(0.01, 0.04, ey);
        float rail = smoothstep(0.09, 0.025, ex) * smoothstep(0.01, 0.035, ex) * smoothstep(0.01, 0.05, ey);

        float dx = abs(vUv.x - 0.5) * 2.0;
        float cc = fract(vUv.y * 2.6 - dx * 0.62 + uTime * 2.35);
        float arrow = smoothstep(0.84, 0.72, dx);
        float band = smoothstep(0.20, 0.30, cc) * smoothstep(0.66, 0.54, cc) * arrow;
        float core = smoothstep(0.32, 0.39, cc) * smoothstep(0.55, 0.46, cc) * arrow;
        float wake = smoothstep(0.02, 0.30, cc) * smoothstep(0.58, 0.30, cc) * arrow * 0.38;

        vec3 chevCol = mix(vec3(1.0, 0.82, 0.16), vec3(0.08, 0.86, 1.0), smoothstep(0.0, 0.85, dx));
        vec3 col = base * mix(0.65, 1.0, inner);
        col += chevCol * (wake * 0.65 + band * 0.95 + core * 0.62) * inner;
        col += vec3(0.12, 0.84, 1.0) * rail * (0.75 + 0.25 * sin(uTime * 5.0 - vUv.y * 12.0));

        vec3 vDir = normalize(cameraPosition - vWorldPos + vec3(0.0, 1e-5, 0.0));
        col += vec3(0.75, 0.90, 1.0) * pow(max(0.0001, 1.0 - clamp(dot(vWorldNorm, vDir), 0.0, 1.0)), 4.0) * 0.22;
        gl_FragColor = vec4(min(col, vec3(1.62)), 1.0);
      }
    `,
  });
}
