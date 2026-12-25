// Opt-in cinematic lighting for the ground view. Classic script, Three.js r160.
// enterGround already sets ACESFilmicToneMapping and exposure 1.05; this keeps that and adds
// a slow day-cycle sun, hemisphere fill, and soft shadow maps.

function setupCinematicLighting(THREE, scene, renderer) {
  const T = THREE || window.THREE;
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFSoftShadowMap;
  renderer.outputColorSpace = T.SRGBColorSpace;

  const hemi = new T.HemisphereLight(0xdfeeff, 0x6b7a52, 1.15);
  scene.add(hemi);

  const sun = new T.DirectionalLight(0xfff0d0, 2.35);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.near = 1;
  sun.shadow.camera.far = 420;
  sun.shadow.camera.left = -90;
  sun.shadow.camera.right = 90;
  sun.shadow.camera.top = 90;
  sun.shadow.camera.bottom = -90;
  sun.shadow.bias = -0.00035;
  sun.shadow.normalBias = 0.04;
  sun.shadow.radius = 2.4;
  scene.add(sun);
  scene.add(sun.target);

  const fill = new T.DirectionalLight(0xb9d4ea, 0.35);
  fill.position.set(-0.4, 0.6, -0.5);
  scene.add(fill);

  function update(t, camPos) {
    // Slow day cycle: one full turn in ~20 minutes of real time, never fully night.
    const day = t * 0.0052;
    const elev = 0.28 + 0.62 * Math.max(0.08, Math.sin(day));
    const az = day * 0.85;
    const dist = 140;
    const cx = camPos ? camPos.x : 0, cy = camPos ? camPos.y : 0, cz = camPos ? camPos.z : 0;
    sun.position.set(cx + Math.cos(az) * dist, cy + elev * dist, cz + Math.sin(az) * dist);
    sun.target.position.set(cx, cy, cz);
    sun.target.updateMatrixWorld();
    const warm = Math.max(0, 1 - elev);
    sun.color.setRGB(1, 0.94 - warm * 0.12, 0.82 - warm * 0.18);
    sun.intensity = 1.4 + elev * 1.3;
    hemi.intensity = 0.85 + elev * 0.45;
    fill.position.set(cx - Math.cos(az) * 80, cy + 50, cz - Math.sin(az) * 80);
  }

  return {sun, hemi, fill, update};
}

function enableShadows(terrainMesh, vegetationMeshes) {
  if (terrainMesh) {
    terrainMesh.receiveShadow = true;
    terrainMesh.castShadow = false;
  }
  const list = !vegetationMeshes ? [] : (Array.isArray(vegetationMeshes) ? vegetationMeshes : [vegetationMeshes]);
  for (const m of list) {
    if (!m) continue;
    m.castShadow = true;
    m.receiveShadow = true;
  }
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {setupCinematicLighting, enableShadows});
}
