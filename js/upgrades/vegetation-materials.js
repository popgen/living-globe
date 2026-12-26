// Opt-in vegetation materials with wind, LOD, and slope rejection.
// Classic script, Three.js r160. Matches enterGround InstancedMesh usage:
// trunk MeshLambert, crown MeshLambert or MeshBasic, cards/grass MeshBasic with alphaTest.

function createVegetationMaterials(THREE, maps) {
  const T = THREE || window.THREE;
  maps = maps || {};
  const barkTex = maps.barkTex || null;
  const leafTex = maps.leafTex || null;
  const grassTex = maps.grassTex || leafTex;

  const trunkMat = new T.MeshLambertMaterial({
    color: barkTex ? 0xc7b8a6 : 0x5b4a3a,
    map: barkTex
  });
  const crownMat = new T.MeshLambertMaterial({
    color: 0x4a7a35,
    map: leafTex
  });
  const cardMat = new T.MeshBasicMaterial({
    map: leafTex,
    alphaTest: 0.45,
    side: T.DoubleSide
  });
  const grassMat = new T.MeshBasicMaterial({
    map: grassTex,
    alphaTest: 0.4,
    side: T.DoubleSide
  });

  if (typeof addWind === 'function') {
    addWind(trunkMat, 0.12, false);
    addWind(crownMat, 0.55, true);
    addWind(cardMat, 0.9, true);
    addWind(grassMat, 1.15, true);
  }

  return {trunkMat, crownMat, cardMat, grassMat};
}

// Hide distant instances by shrinking them; restore when close. Call from the frame loop.
function updateVegetationLOD(meshes, camPos, opts) {
  opts = opts || {};
  const near = opts.near || 90, far = opts.far || 420;
  const list = !meshes ? [] : (Array.isArray(meshes) ? meshes : [meshes]);
  const T = window.THREE;
  const m4 = new T.Matrix4(), pos = new T.Vector3(), quat = new T.Quaternion(), scl = new T.Vector3();
  for (const mesh of list) {
    if (!mesh || !mesh.isInstancedMesh) continue;
    if (!mesh.userData.lodBase) {
      mesh.userData.lodBase = [];
      for (let i = 0; i < mesh.count; i++) {
        mesh.getMatrixAt(i, m4);
        mesh.userData.lodBase.push(m4.clone());
      }
    }
    for (let i = 0; i < mesh.count; i++) {
      m4.copy(mesh.userData.lodBase[i]);
      m4.decompose(pos, quat, scl);
      const d = camPos ? Math.hypot(pos.x - camPos.x, pos.z - camPos.z) : 0;
      const k = d < near ? 1 : d > far ? 0.0001 : 1 - (d - near) / (far - near);
      m4.compose(pos, quat, scl.multiplyScalar(Math.max(k, 0.0001)));
      mesh.setMatrixAt(i, m4);
    }
    mesh.instanceMatrix.needsUpdate = true;
  }
}

// Reject placement on steep ground or water. hAt / wet match enterGround helpers.
function slopeRejectPlacement(x, z, hAt, wet, opts) {
  opts = opts || {};
  if (typeof wet === 'function' && wet(x, z)) return false;
  if (typeof hAt !== 'function') return true;
  const e = opts.eps || 2.5;
  const hx = (hAt(x + e, z) - hAt(x - e, z)) / (2 * e);
  const hz = (hAt(x, z + e) - hAt(x, z - e)) / (2 * e);
  const slope = Math.hypot(hx, hz);
  const maxSlope = opts.maxSlope == null ? 0.55 : opts.maxSlope;
  return slope <= maxSlope;
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {createVegetationMaterials, updateVegetationLOD, slopeRejectPlacement});
}
