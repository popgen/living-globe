// Opt-in richer atmosphere: procedural sky dome, sun glow, subtle cloud noise, exponential fog.
// Classic script, Three.js r160. Follows the camera the same way skyDome() does in enterGround.

function setupRicherAtmosphere(THREE, scene, renderer) {
  const T = THREE || window.THREE;
  const uniforms = {
    uTime: {value: 0},
    uSunDirection: {value: new T.Vector3(0.5, 1, 0.3).normalize()},
    uZenith: {value: new T.Color(0x3f7fc9)},
    uHorizon: {value: new T.Color(0xd4e6f3)},
    uSunColor: {value: new T.Color(0xfff1c8)}
  };
  const mat = new T.ShaderMaterial({
    uniforms,
    side: T.BackSide,
    depthWrite: false,
    fog: false,
    toneMapped: false,
    vertexShader: `
      varying vec3 vWorld;
      void main() {
        vec4 w = modelMatrix * vec4(position, 1.0);
        vWorld = w.xyz;
        gl_Position = projectionMatrix * viewMatrix * w;
      }`,
    fragmentShader: `
      uniform float uTime;
      uniform vec3 uSunDirection, uZenith, uHorizon, uSunColor;
      varying vec3 vWorld;
      float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p){
        vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
        return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y);
      }
      void main() {
        vec3 dir = normalize(vWorld - cameraPosition);
        float h = clamp(dir.y * 0.5 + 0.5, 0.0, 1.0);
        vec3 col = mix(uHorizon, uZenith, pow(h, 0.55));
        float sun = pow(max(dot(dir, normalize(uSunDirection)), 0.0), 180.0);
        float glow = pow(max(dot(dir, normalize(uSunDirection)), 0.0), 8.0);
        col += uSunColor * (sun * 1.4 + glow * 0.22);
        vec2 cuv = dir.xz / max(dir.y + 0.15, 0.08) * 1.6 + vec2(uTime * 0.004, uTime * 0.002);
        float clouds = noise(cuv) * 0.55 + noise(cuv * 2.3) * 0.3 + noise(cuv * 5.1) * 0.15;
        clouds = smoothstep(0.52, 0.78, clouds) * smoothstep(0.02, 0.22, dir.y);
        col = mix(col, vec3(0.92, 0.94, 0.96), clouds * 0.45);
        gl_FragColor = vec4(col, 1.0);
      }`
  });
  const dome = new T.Mesh(new T.SphereGeometry(8500, 32, 16), mat);
  dome.frustumCulled = false;
  dome.name = 'upgradeSkyDome';
  scene.add(dome);

  scene.fog = new T.FogExp2(0xcfe2f0, 0.00028);
  if (renderer) renderer.setClearColor(0xbcd7ea, 1);

  function update(t, sunPos) {
    uniforms.uTime.value = t;
    if (sunPos) {
      if (sunPos.isVector3) uniforms.uSunDirection.value.copy(sunPos).normalize();
      else uniforms.uSunDirection.value.set(sunPos.x || 0, sunPos.y || 1, sunPos.z || 0).normalize();
    }
    const elev = Math.max(0, uniforms.uSunDirection.value.y);
    const fogCol = new T.Color().setRGB(0.72 + elev * 0.1, 0.82 + elev * 0.06, 0.90);
    if (scene.fog && scene.fog.color) scene.fog.color.copy(fogCol);
  }

  return {dome, uniforms, update};
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {setupRicherAtmosphere});
}
