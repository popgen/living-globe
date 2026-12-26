// Opt-in terrain blend on top of the satellite drape. Classic script, Three.js r160.
// Preserves gmat.map (Esri satellite). Chains the existing onBeforeCompile from enterGround
// so path grit / canopy shade stay if they were already installed.

function setupAdvancedTerrainMaterial(gmat, opts) {
  if (!gmat) return gmat;
  opts = opts || {};
  const T = window.THREE;
  const rockTint = opts.rockTint || (T ? new T.Color(0x6d675c) : null);
  const grassTint = opts.grassTint || (T ? new T.Color(0x4f7a38) : null);
  const prev = gmat.onBeforeCompile;
  gmat.onBeforeCompile = (shader, renderer) => {
    if (typeof prev === 'function') prev(shader, renderer);
    shader.uniforms.uRockTint = {value: rockTint};
    shader.uniforms.uGrassTint = {value: grassTint};
    shader.uniforms.uBlendTime = {value: 0};
    shader.uniforms.uDetailScale = {value: opts.detailScale || 0.085};
    if (!shader.fragmentShader.includes('uRockTint')) {
      shader.fragmentShader = `uniform vec3 uRockTint, uGrassTint;
uniform float uBlendTime, uDetailScale;
float tbHash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float tbNoise(vec2 p){
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  float a = tbHash(i), b = tbHash(i + vec2(1.0, 0.0)), c = tbHash(i + vec2(0.0, 1.0)), d = tbHash(i + vec2(1.0, 1.0));
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
vec3 triplanarRock(vec3 wp, vec3 n, float scale){
  vec3 bw = pow(abs(n), vec3(4.0)); bw /= max(dot(bw, vec3(1.0)), 1e-4);
  float x = tbNoise(wp.zy * scale) * 0.65 + tbNoise(wp.zy * scale * 3.1) * 0.35;
  float y = tbNoise(wp.xz * scale) * 0.65 + tbNoise(wp.xz * scale * 3.1) * 0.35;
  float z = tbNoise(wp.xy * scale) * 0.65 + tbNoise(wp.xy * scale * 3.1) * 0.35;
  float v = x * bw.x + y * bw.y + z * bw.z;
  return vec3(0.42 + v * 0.38, 0.40 + v * 0.34, 0.36 + v * 0.28);
}
` + shader.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
{
  vec3 sat = diffuseColor.rgb;
  vec3 n = vec3(0.0, 1.0, 0.0);
  #ifndef FLAT_SHADED
    n = normalize(vNormal);
  #endif
  #ifdef USE_ENVMAP
  #endif
  float slope = 1.0 - clamp(n.y, 0.0, 1.0);
  float dist = gl_FragCoord.z / gl_FragCoord.w;
  float detailFade = 1.0 - smoothstep(40.0, 280.0, dist);
  vec3 wp = vec3(0.0);
  #ifdef USE_MAP
    wp = vec3((vMapUv.x - 0.5) * 2400.0, 0.0, (vMapUv.y - 0.5) * 2400.0);
  #endif
  float hNoise = tbNoise(wp.xz * 0.035) * 0.65 + tbNoise(wp.xz * 0.11) * 0.35;
  float rockMask = smoothstep(0.28, 0.62, slope + (hNoise - 0.5) * 0.18);
  float grassPoke = smoothstep(0.42, 0.78, hNoise) * (1.0 - smoothstep(0.55, 0.88, slope));
  vec3 rock = triplanarRock(wp, n, uDetailScale) * uRockTint * 1.35;
  vec3 grass = sat * mix(vec3(1.0), uGrassTint * 1.55, 0.35);
  vec3 blended = mix(sat, mix(grass, rock, rockMask), 0.72);
  blended = mix(blended, grass, grassPoke * 0.55);
  blended = mix(sat, blended, detailFade);
  float valley = smoothstep(0.0, 0.35, 1.0 - n.y) * (1.0 - slope);
  blended *= 1.0 - valley * 0.12;
  diffuseColor.rgb = mix(sat, blended, 0.92);
}
`);
    }
    gmat.userData = gmat.userData || {};
    gmat.userData.shader = shader;
  };
  gmat.needsUpdate = true;
  gmat.userData = gmat.userData || {};
  gmat.userData.advancedTerrain = true;
  return gmat;
}

function updateAdvancedTerrain(gmat, t) {
  const sh = gmat && gmat.userData && gmat.userData.shader;
  if (sh && sh.uniforms.uBlendTime) sh.uniforms.uBlendTime.value = t;
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {setupAdvancedTerrainMaterial, updateAdvancedTerrain});
}
