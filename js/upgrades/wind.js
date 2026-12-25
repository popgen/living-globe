// Opt-in wind for ground-view vegetation. Classic script, Three.js r160 global THREE.
// Does not load unless a later change adds a script tag. Chains any existing onBeforeCompile.
// InstancedMesh: add InstancedBufferAttribute "windPhase" (1 float per instance) for per-tree phase.

function windTHREE() {
  if (!window.THREE) throw new Error('wind.js needs the global THREE from three@0.160.0');
  return window.THREE;
}

function chainOnBeforeCompile(material, hook) {
  const prev = material.onBeforeCompile;
  material.onBeforeCompile = (shader, renderer) => {
    if (typeof prev === 'function') prev(shader, renderer);
    hook(shader, renderer);
  };
  material.needsUpdate = true;
}

function ensureWindUniforms(material) {
  material.userData = material.userData || {};
  if (!material.userData.windUniforms) {
    material.userData.windUniforms = {
      uWindTime: {value: 0},
      uWindStrength: {value: 1},
      uWindDir: {value: new (windTHREE().Vector2)(0.82, 0.57)},
      uWindLeaf: {value: 0}
    };
  }
  return material.userData.windUniforms;
}

// Height-based multi-frequency gust. Trunks stay planted; leaves flutter.
// strength: typical 0.15 trunks, 0.55 crowns, 0.9 cards, 1.2 grass.
function addWind(material, strength, isLeaf) {
  if (!material) return material;
  const uniforms = ensureWindUniforms(material);
  uniforms.uWindStrength.value = strength == null ? 1 : strength;
  uniforms.uWindLeaf.value = isLeaf ? 1 : 0;
  if (material.userData.windApplied) return material;
  material.userData.windApplied = true;

  chainOnBeforeCompile(material, shader => {
    const u = ensureWindUniforms(material);
    shader.uniforms.uWindTime = u.uWindTime;
    shader.uniforms.uWindStrength = u.uWindStrength;
    shader.uniforms.uWindDir = u.uWindDir;
    shader.uniforms.uWindLeaf = u.uWindLeaf;

    if (!shader.vertexShader.includes('uWindTime')) {
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `#include <common>
uniform float uWindTime;
uniform float uWindStrength;
uniform vec2 uWindDir;
uniform float uWindLeaf;
#ifdef USE_INSTANCING
attribute float windPhase;
#endif
float windHash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
`)
        .replace('#include <begin_vertex>', `#include <begin_vertex>
{
  vec3 windWorld = transformed;
  #ifdef USE_INSTANCING
    windWorld = (instanceMatrix * vec4(transformed, 1.0)).xyz;
  #endif
  float h = max(transformed.y, 0.0);
  float plant = smoothstep(0.02, 0.35, h);
  float tip = plant * plant;
  float phase = windHash(windWorld.xz);
  #ifdef USE_INSTANCING
    phase += windPhase + instanceMatrix[3][0] * 0.013 + instanceMatrix[3][2] * 0.017;
  #endif
  float gust = 0.55 + 0.28 * sin(uWindTime * 0.37 + phase) + 0.17 * sin(uWindTime * 0.13 + phase * 2.1);
  float sway = sin(uWindTime * 1.65 + phase * 6.283) + 0.32 * sin(uWindTime * 3.15 + phase * 4.0);
  float flutter = uWindLeaf * (sin(uWindTime * 7.4 + phase * 9.0 + h * 3.0) * 0.22 + sin(uWindTime * 11.0 + windWorld.x) * 0.08);
  vec2 dir = normalize(uWindDir + vec2(1e-4));
  float amp = uWindStrength * gust * tip * (0.045 + 0.12 * uWindLeaf);
  transformed.x += (dir.x * sway + flutter) * amp * h;
  transformed.z += (dir.y * sway + flutter * 0.7) * amp * h;
  transformed.y -= abs(sway) * amp * 0.18 * h;
}
`);
    }
    material.userData.shader = shader;
  });
  return material;
}

function updateWindUniforms(materials, t) {
  const list = !materials ? [] : (Array.isArray(materials) ? materials : [materials]);
  for (const m of list) {
    if (!m) continue;
    const u = m.userData && m.userData.windUniforms;
    if (u) u.uWindTime.value = t;
    const sh = m.userData && m.userData.shader;
    if (sh && sh.uniforms && sh.uniforms.uWindTime) sh.uniforms.uWindTime.value = t;
  }
}

// Attach a per-instance phase buffer so InstancedMesh trees do not sway in lockstep.
function attachWindPhase(mesh, count) {
  const T = windTHREE();
  const n = count || (mesh && mesh.count) || 0;
  const phases = new Float32Array(n);
  for (let i = 0; i < n; i++) phases[i] = Math.random() * 6.2831853;
  const attr = new T.InstancedBufferAttribute(phases, 1);
  mesh.geometry.setAttribute('windPhase', attr);
  return attr;
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {addWind, updateWindUniforms, attachWindPhase});
}
