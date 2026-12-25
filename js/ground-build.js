// Minecraft-style place and break for the drawn Stand here view only.
// Blocks use local ground materials and sit on a 1 metre grid.

function blockPalette(composition) {
  const c = composition || {};
  if (c.ground === 'sand' || c.id === 'desert') return [
    {id: 'sand', label: 'Sand', color: 0xc2a36b},
    {id: 'stone', label: 'Stone', color: 0x7a756c},
    {id: 'wood', label: 'Wood', color: 0x8a5a32},
    {id: 'dirt', label: 'Dirt', color: 0x6b5340}
  ];
  if (c.ground === 'rock' || c.id === 'volcanic' || c.id === 'bare_rock') return [
    {id: 'stone', label: 'Stone', color: 0x6a6560},
    {id: 'dirt', label: 'Dirt', color: 0x5a4a3c},
    {id: 'wood', label: 'Wood', color: 0x8a5a32},
    {id: 'grass', label: 'Grass', color: 0x5d8a3a}
  ];
  if (c.ground === 'ice' || c.id === 'ice') return [
    {id: 'ice', label: 'Ice', color: 0xd5e4ee},
    {id: 'stone', label: 'Stone', color: 0x7a756c},
    {id: 'wood', label: 'Wood', color: 0x8a5a32},
    {id: 'dirt', label: 'Dirt', color: 0x6b5340}
  ];
  return [
    {id: 'grass', label: 'Grass', color: 0x5d8a3a},
    {id: 'dirt', label: 'Dirt', color: 0x6b5340},
    {id: 'wood', label: 'Wood', color: 0x8a5a32},
    {id: 'stone', label: 'Stone', color: 0x7a756c}
  ];
}

function createGroundBuild(opts) {
  const T = opts.T, scene = opts.scene, cam = opts.cam, canvas = opts.canvas;
  const palette = blockPalette(opts.composition);
  const counts = {};
  palette.forEach(p => { counts[p.id] = 24; });
  const blocks = new Map();
  const obstacles = [];
  let selected = 0, buildOn = false, breakMode = false;
  const ray = new T.Raycaster();
  const ghost = new T.Mesh(new T.BoxGeometry(1.02, 1.02, 1.02), new T.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.28, depthWrite: false}));
  ghost.visible = false;
  scene.add(ghost);

  const root = opts.root || document.getElementById('ground');
  const bar = document.createElement('div');
  bar.id = 'gbuildbar';
  bar.hidden = true;
  const toggle = document.getElementById('gbuild') || document.createElement('button');
  toggle.id = 'gbuild';
  toggle.className = 'pill';
  toggle.type = 'button';
  toggle.textContent = 'Build';
  const placeBtn = document.createElement('button');
  placeBtn.className = 'pill';
  placeBtn.type = 'button';
  placeBtn.textContent = 'Place';
  const breakBtn = document.createElement('button');
  breakBtn.className = 'pill';
  breakBtn.type = 'button';
  breakBtn.textContent = 'Break';
  const slots = palette.map((p, i) => {
    const b = document.createElement('button');
    b.className = 'slot';
    b.type = 'button';
    b.dataset.kind = p.id;
    b.onclick = () => { selected = i; breakMode = false; paintBar(); };
    bar.append(b);
    return b;
  });
  bar.append(placeBtn, breakBtn);
  if (!toggle.parentNode) root.append(toggle);
  root.append(bar);

  function keyOf(ix, iy, iz) { return ix + ',' + iy + ',' + iz; }
  function paintBar() {
    toggle.setAttribute('aria-pressed', buildOn ? 'true' : 'false');
    toggle.textContent = buildOn ? 'Building' : 'Build';
    bar.hidden = !buildOn;
    slots.forEach((b, i) => {
      const p = palette[i];
      b.textContent = p.label + ' ' + counts[p.id];
      b.classList.toggle('on', i === selected && !breakMode);
      b.style.background = '#' + p.color.toString(16).padStart(6, '0');
    });
    breakBtn.classList.toggle('on', breakMode);
    placeBtn.classList.toggle('on', !breakMode);
  }
  function setBuild(on) {
    buildOn = !!on;
    if (!buildOn) { breakMode = false; ghost.visible = false; }
    paintBar();
  }
  toggle.onclick = () => setBuild(!buildOn);
  placeBtn.onclick = () => { breakMode = false; paintBar(); placeAimed(); };
  breakBtn.onclick = () => { breakMode = true; paintBar(); breakAimed(); };

  function groundY(ix, iz) {
    return opts.hAt(ix + 0.5, iz + 0.5);
  }
  function occupied(ix, iy, iz) { return blocks.has(keyOf(ix, iy, iz)); }
  function playerHitsAt(ix, iz, bot, top) {
    const px = opts.P.x, pz = opts.P.z, feet = opts.feet ? opts.feet() : opts.hAt(px, pz);
    const cx = ix + 0.5, cz = iz + 0.5;
    return Math.abs(px - cx) < 0.85 && Math.abs(pz - cz) < 0.85 && feet < top - 0.05 && feet + 1.7 > bot;
  }

  function aim() {
    const rect = canvas.getBoundingClientRect();
    ray.setFromCamera(new T.Vector2(0, 0), cam);
    ray.far = 7;
    const meshes = [];
    for (const b of blocks.values()) meshes.push(b.mesh);
    if (opts.ground) meshes.push(opts.ground);
    const hit = ray.intersectObjects(meshes, false)[0];
    if (!hit) return null;
    const p = hit.point, n = hit.face ? hit.face.normal.clone().transformDirection(hit.object.matrixWorld) : new T.Vector3(0, 1, 0);
    if (hit.object.userData.block) {
      const b = hit.object.userData.block;
      return {
        breakAt: b,
        ix: b.ix + Math.round(n.x),
        iy: Math.max(0, b.iy + Math.round(n.y)),
        iz: b.iz + Math.round(n.z)
      };
    }
    const ix = Math.floor(p.x), iz = Math.floor(p.z);
    let iy = 0;
    while (occupied(ix, iy, iz)) iy++;
    return {ix, iy, iz, breakAt: null};
  }

  function addBlock(ix, iy, iz, kind) {
    if (occupied(ix, iy, iz)) return false;
    if (Math.abs(ix + 0.5) > opts.lim || Math.abs(iz + 0.5) > opts.lim) return false;
    if (opts.wet(ix + 0.5, iz + 0.5) && iy === 0) return false;
    const gy = groundY(ix, iz), bot = gy + iy, top = bot + 1;
    if (playerHitsAt(ix, iz, bot, top)) return false;
    const pal = palette.find(p => p.id === kind) || palette[0];
    const mesh = new T.Mesh(new T.BoxGeometry(1, 1, 1), new T.MeshLambertMaterial({color: pal.color}));
    mesh.position.set(ix + 0.5, bot + 0.5, iz + 0.5);
    const rec = {ix, iy, iz, kind: pal.id, mesh, bot, top};
    mesh.userData.block = rec;
    scene.add(mesh);
    blocks.set(keyOf(ix, iy, iz), rec);
    obstacles.push({kind: 'built', x: ix + 0.5, z: iz + 0.5, r: 0.72, half: 0.52, top, mesh, block: rec});
    return true;
  }
  function removeBlock(rec) {
    if (!rec) return false;
    blocks.delete(keyOf(rec.ix, rec.iy, rec.iz));
    scene.remove(rec.mesh);
    rec.mesh.geometry.dispose();
    rec.mesh.material.dispose();
    const i = obstacles.findIndex(o => o.block === rec);
    if (i >= 0) obstacles.splice(i, 1);
    counts[rec.kind] = (counts[rec.kind] || 0) + 1;
    paintBar();
    return true;
  }
  function placeAimed() {
    if (!buildOn) return false;
    const hit = aim();
    if (!hit) return false;
    const kind = palette[selected].id;
    if (counts[kind] <= 0) return false;
    if (!addBlock(hit.ix, hit.iy, hit.iz, kind)) return false;
    counts[kind]--;
    paintBar();
    return true;
  }
  function breakAimed() {
    if (!buildOn) return false;
    const hit = aim();
    if (!hit || !hit.breakAt) return false;
    return removeBlock(hit.breakAt);
  }
  function use() {
    if (!buildOn) return false;
    return breakMode ? breakAimed() : placeAimed();
  }
  function select(i) {
    if (i < 0 || i >= palette.length) return;
    selected = i; breakMode = false; paintBar();
  }
  function frame() {
    if (!buildOn) { ghost.visible = false; return; }
    const hit = aim();
    if (!hit || breakMode) { ghost.visible = false; return; }
    ghost.visible = true;
    ghost.position.set(hit.ix + 0.5, groundY(hit.ix, hit.iz) + hit.iy + 0.5, hit.iz + 0.5);
    ghost.material.color.set(palette[selected].color);
  }

  canvas.addEventListener('contextmenu', e => { if (buildOn) { e.preventDefault(); breakAimed(); } });
  paintBar();
  return {
    obstacles, blocks, palette, counts,
    get on() { return buildOn; },
    setBuild, use, placeAimed, breakAimed, select, frame, addBlock,
    dispose() {
      for (const b of [...blocks.values()]) {
        scene.remove(b.mesh);
        b.mesh.geometry.dispose();
        b.mesh.material.dispose();
      }
      blocks.clear();
      scene.remove(ghost);
      ghost.geometry.dispose();
      ghost.material.dispose();
      bar.remove();
      toggle.onclick = null;
      toggle.textContent = 'Build';
      toggle.setAttribute('aria-pressed', 'false');
    }
  };
}
