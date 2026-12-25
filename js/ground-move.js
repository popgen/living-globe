// Lightweight jump, step-up, and nearby interaction for the drawn Stand here view only.
// Classic script. Does not run on the satellite globe or the 360 photo walk.

function createGroundMove(opts) {
  const T = opts.T, scene = opts.scene, hAt = opts.hAt, wet = opts.wet, lim = opts.lim;
  const composition = opts.composition || {};
  const obstacles = [];
  const rockCount = composition.ground === 'rock' || composition.id === 'volcanic' || composition.id === 'bare_rock' || composition.id === 'desert' ? 18 : composition.vegetation === 'none' ? 10 : 8;
  const logCount = composition.vegetation === 'forest' || composition.vegetation === 'dense' ? 8 : 0;

  function addRock(x, z, s) {
    const mesh = new T.Mesh(new T.DodecahedronGeometry(s, 0), new T.MeshLambertMaterial({color: composition.ground === 'sand' ? 0xb08958 : 0x6e675e}));
    const ground = hAt(x, z);
    mesh.position.set(x, ground + s * 0.45, z);
    mesh.rotation.set(Math.random(), Math.random() * 6, Math.random());
    mesh.castShadow = true;
    scene.add(mesh);
    obstacles.push({kind:'rock', x, z, r: s * 0.85, top: ground + s * 0.9, mesh});
  }
  function addLog(x, z, len) {
    const mesh = new T.Mesh(new T.CylinderGeometry(0.22, 0.26, len, 7), new T.MeshLambertMaterial({color: 0x6b4a32}));
    const ground = hAt(x, z);
    mesh.position.set(x, ground + 0.24, z);
    mesh.rotation.z = Math.PI / 2;
    mesh.rotation.y = Math.random() * 6;
    scene.add(mesh);
    obstacles.push({kind:'log', x, z, r: len * 0.42, top: ground + 0.48, mesh});
  }
  for (let i = 0, n = 0; i < 80 && n < rockCount; i++) {
    const a = Math.random() * 6.283, r = 4 + Math.random() * 70;
    const x = opts.start.x + Math.cos(a) * r, z = opts.start.z + Math.sin(a) * r;
    if (Math.abs(x) > lim || Math.abs(z) > lim || wet(x, z)) continue;
    addRock(x, z, 0.28 + Math.random() * 0.55); n++;
  }
  for (let i = 0, n = 0; i < 40 && n < logCount; i++) {
    const a = Math.random() * 6.283, r = 6 + Math.random() * 60;
    const x = opts.start.x + Math.cos(a) * r, z = opts.start.z + Math.sin(a) * r;
    if (Math.abs(x) > lim || Math.abs(z) > lim || wet(x, z)) continue;
    addLog(x, z, 1.4 + Math.random() * 1.6); n++;
  }

  const body = {hop: 0, vy: 0, grounded: true, wantJump: false};

  function support(x, z) {
    let y = hAt(x, z), block = null;
    const extra = typeof opts.extraObstacles === 'function' ? opts.extraObstacles() : [];
    for (const o of obstacles.concat(extra || [])) {
      if (o.halfX || o.halfZ) { if (Math.abs(x - o.x) > (o.halfX || o.half || 0.5) || Math.abs(z - o.z) > (o.halfZ || o.half || 0.5)) continue; }
      else if (o.half) { if (Math.abs(x - o.x) > o.half || Math.abs(z - o.z) > o.half) continue; }
      else if (Math.hypot(x - o.x, z - o.z) > o.r) continue;
      if (o.top > y) y = o.top;
      if (o.top - hAt(x, z) > 0.55) block = o;
    }
    return {y, block};
  }

  function jump() {
    if (body.grounded) body.wantJump = true;
  }

  function tryMove(nx, nz) {
    const feet = support(opts.P.x, opts.P.z).y + body.hop;
    const next = support(nx, nz);
    if (next.block && feet < next.block.top - 0.08) return false;
    if (Math.abs(nx) >= lim || Math.abs(nz) >= lim) return false;
    if (wet(nx, nz) && support(nx, nz).y <= hAt(nx, nz) + 0.05) return false;
    opts.P.x = nx; opts.P.z = nz;
    return true;
  }

  function update(dt) {
    if (body.wantJump && body.grounded) { body.vy = 5.8; body.grounded = false; }
    body.wantJump = false;
    body.vy -= 14 * dt;
    body.hop += body.vy * dt;
    const floor = support(opts.P.x, opts.P.z).y;
    if (body.hop <= 0) { body.hop = 0; body.vy = 0; body.grounded = true; }
    return floor + 1.7 + body.hop;
  }

  function nearby(critters, crowns) {
    let best = null, bestD = 4.2;
    for (const c of critters || []) {
      if (!c.sp) continue;
      const d = Math.hypot(c.sp.position.x - opts.P.x, c.sp.position.z - opts.P.z);
      if (d < bestD) { bestD = d; best = {it: c.it, kind: 'animal'}; }
    }
    for (const o of crowns || []) {
      const p = new T.Vector3();
      o.getWorldPosition ? o.getWorldPosition(p) : p.copy(o.position);
      // Instanced trees do not have one useful position; skip unless a sprite-like object.
      if (o.isInstancedMesh) continue;
      const d = Math.hypot(p.x - opts.P.x, p.z - opts.P.z);
      if (d < bestD) { bestD = d; best = {it: o.userData && o.userData.it, kind: 'plant'}; }
    }
    return best && best.it ? best : null;
  }

  function dispose() {
    for (const o of obstacles) {
      scene.remove(o.mesh);
      o.mesh.geometry.dispose();
      o.mesh.material.dispose();
    }
  }

  return {jump, tryMove, update, nearby, dispose, body, obstacles};
}
