// Opt-in water material for the ground view. Classic script, Three.js r160.
// Matches js/ground.js: water sheet uses a canvas alphaMap from the W mask, optional sky panorama,
// and hullCenter (x, heading, z) for the sailing keel darkening.

function waterTHREE(THREE) {
  const T = THREE || window.THREE;
  if (!T) throw new Error('advanced-water.js needs THREE r160');
  return T;
}

function makeWaterNormalTexture(T, size) {
  const S = size || 128, c = document.createElement('canvas');
  c.width = c.height = S;
  const x = c.getContext('2d'), d = x.createImageData(S, S), k = 6.2831853 / S;
  const h = (u, v) => Math.sin(k * (3 * u + 2 * v)) + .7 * Math.sin(k * (5 * u - 4 * v) + 1)
    + .5 * Math.sin(k * (9 * v + u) + 2) + .35 * Math.sin(k * (13 * u + 7 * v) + 4);
  for (let v = 0; v < S; v++) for (let u = 0; u < S; u++) {
    const dx = h(u + 1, v) - h(u - 1, v), dy = h(u, v + 1) - h(u, v - 1), l = Math.hypot(dx, dy, 2), p = (v * S + u) * 4;
    d.data[p] = (-dx / l * .5 + .5) * 255;
    d.data[p + 1] = (-dy / l * .5 + .5) * 255;
    d.data[p + 2] = (2 / l * .5 + .5) * 255;
    d.data[p + 3] = 255;
  }
  x.putImageData(d, 0, 0);
  const t = new T.CanvasTexture(c);
  t.wrapS = t.wrapT = T.RepeatWrapping;
  t.repeat.set(700, 700);
  return t;
}

// Dual-scale scrolling normals, Fresnel sky, depth colour, shore foam, keel.
// geometry is accepted so callers can pass the same cloned plane used in enterGround.
function createAdvancedWater(THREE, geometry, alphaMap, panorama) {
  const T = waterTHREE(THREE);
  const n1 = makeWaterNormalTexture(T, 128);
  const n2 = makeWaterNormalTexture(T, 64);
  n2.repeat.set(180, 180);
  const mat = new T.MeshPhongMaterial({
    color: 0x2f6f86,
    shininess: 160,
    specular: 0xdff2ff,
    transparent: true,
    opacity: panorama ? 0.98 : 0.9,
    alphaMap: alphaMap || null,
    depthWrite: false,
    normalMap: n1,
    normalScale: new T.Vector2(0.55, 0.55)
  });
  const hull = new T.Vector3(1e6, 0, 1e6);
  mat.userData.hullCenter = hull;
  mat.userData.normalMaps = [n1, n2];
  mat.onBeforeCompile = shader => {
    shader.uniforms.uTime = {value: 0};
    shader.uniforms.uNormalB = {value: n2};
    shader.uniforms.hullCenter = {value: hull};
    shader.uniforms.skyPhoto = {value: panorama || n1};
    shader.uniforms.uHasSky = {value: panorama ? 1 : 0};
    shader.uniforms.uDeep = {value: new T.Color(0x0a2a32)};
    shader.uniforms.uShallow = {value: new T.Color(0x3d8a78)};
    shader.fragmentShader = 'uniform sampler2D skyPhoto, uNormalB;\nuniform vec3 hullCenter, uDeep, uShallow;\nuniform float uTime, uHasSky;\n'
      + shader.fragmentShader.replace('#include <opaque_fragment>', `
        vec3 eye = normalize(vViewPosition);
        vec3 worldEye = inverseTransformDirection(eye, viewMatrix);
        vec2 baseUv = vec2(0.0);
        #ifdef USE_NORMALMAP
          baseUv = vNormalMapUv;
        #elif defined( USE_UV )
          baseUv = vUv;
        #endif
        vec2 uvA = baseUv + vec2(uTime * 0.012, uTime * 0.007);
        vec2 uvB = mat2(0.49, 0.31, -0.31, 0.49) * baseUv * 1.85 + vec2(-uTime * 0.021, uTime * 0.016);
        vec3 nA = texture2D(normalMap, uvA).xyz * 2.0 - 1.0;
        vec3 nB = texture2D(uNormalB, uvB).xyz * 2.0 - 1.0;
        vec3 wave = normalize(vec3(nA.x * 0.55 + nB.x * 0.35, 1.0, nA.y * 0.55 + nB.y * 0.35));
        vec3 up = inverseTransformDirection(wave, viewMatrix);
        vec3 reflected = reflect(-worldEye, up);
        float skyU = atan(reflected.z, -reflected.x) / 6.2831853 + 0.5;
        float skyV = 0.5 + asin(clamp(abs(reflected.y), 0.0, 1.0)) / 3.14159265;
        vec3 cloud = texture2D(skyPhoto, vec2(fract(skyU + 0.5), skyV)).rgb;
        vec3 skyCol = mix(vec3(0.55, 0.72, 0.86), cloud * 0.66, uHasSky);
        float fresnel = 0.035 + 0.79 * pow(1.0 - clamp(dot(up, worldEye), 0.0, 1.0), 4.0);
        float depthHint = clamp(length(vViewPosition) / 180.0, 0.0, 1.0);
        vec3 body = mix(uShallow, uDeep, depthHint);
        outgoingLight = mix(body, skyCol, fresnel);
        float shore = 0.0;
        #ifdef USE_ALPHAMAP
          float aC = texture2D(alphaMap, vAlphaMapUv).g;
          float aX = texture2D(alphaMap, vAlphaMapUv + vec2(0.002, 0.0)).g;
          float aZ = texture2D(alphaMap, vAlphaMapUv + vec2(0.0, 0.002)).g;
          shore = smoothstep(0.15, 0.85, abs(aC - aX) + abs(aC - aZ));
        #endif
        float foam = shore * (0.45 + 0.55 * sin(uTime * 2.4 + baseUv.x * 40.0 + baseUv.y * 28.0));
        outgoingLight = mix(outgoingLight, vec3(0.86, 0.92, 0.90), foam * 0.55);
        vec2 delta = cameraPosition.xz - worldEye.xz * length(vViewPosition) - hullCenter.xz;
        vec2 axis = vec2(sin(hullCenter.y), cos(hullCenter.y));
        float keel = length(vec2(dot(delta, axis) / 14.0, dot(delta, vec2(axis.y, -axis.x)) / 5.0));
        outgoingLight *= 0.32 + 0.68 * smoothstep(0.42, 1.16, keel);
        #include <opaque_fragment>`);
    mat.userData.shader = shader;
  };
  mat.customProgramCacheKey = () => 'living-advanced-water-' + (panorama ? 'sky' : 'nosky') + '-' + (alphaMap ? 'mask' : 'nomask');
  mat.userData.geometryHint = geometry || null;
  return mat;
}

function updateAdvancedWater(material, t, hullVec) {
  if (!material) return;
  const sh = material.userData && material.userData.shader;
  if (sh && sh.uniforms.uTime) sh.uniforms.uTime.value = t;
  if (hullVec && material.userData.hullCenter) material.userData.hullCenter.copy(hullVec);
  const maps = material.userData && material.userData.normalMaps;
  if (maps) {
    maps[0].offset.set(t * 0.012, t * 0.007);
    maps[1].offset.set(-t * 0.021, t * 0.016);
  }
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {createAdvancedWater, updateAdvancedWater});
}
