// Simple homestead pieces for the drawn Stand here view.
// Houses, gardens, and wells use the trees and ground of the place you are standing.

function homesteadName(taxon) {
  if (!taxon) return '';
  return taxon.preferred_common_name || taxon.name || '';
}

function homesteadTitle(name) {
  return String(name || '').replace(/\b\w/g, c => c.toUpperCase());
}

function homesteadMaterials(flora, composition) {
  const trees = (flora && flora.trees) || [];
  let best = null;
  for (const s of trees) {
    if (!best || (s.w || 0) > (best.w || 0)) best = s;
  }
  const raw = homesteadName(best && best.it && best.it.taxon);
  const form = best ? best.form : '';
  const ground = (composition && composition.ground) || 'soil';
  const id = (composition && composition.id) || '';
  let timber = raw || (form === 'conifer' ? 'pine' : form === 'palm' ? 'palm' : form === 'tropical' ? 'hardwood' : trees.length ? 'timber' : '');
  if (/\bpines?\b/i.test(raw)) timber = raw.replace(/\btrees?\b/i, '').trim() || 'pine';
  timber = homesteadTitle(timber);
  let wood = timber, house = 'Timber house', style = 'timber', wall = 0x8a5a32, roof = 0x5c3a24;
  if (timber && (form === 'conifer' || /\b(Pine|Fir|Spruce|Cedar|Larch|Hemlock)s?\b/.test(timber))) {
    house = timber + ' house';
    style = 'logs';
    wall = 0x8d6236;
    roof = 0x6e4630;
  } else if (timber && (form === 'palm' || /\bPalms?\b/.test(timber))) {
    house = timber + ' hut';
    style = 'thatch';
    wall = 0xc4a46a;
    roof = 0x6f8a3a;
  } else if (timber) {
    house = timber + ' house';
    style = 'timber';
    wall = 0x7a5230;
    roof = 0x4a3428;
  } else if (ground === 'sand' || id === 'desert') {
    house = 'Adobe house';
    style = 'adobe';
    wall = 0xc2a36b;
    roof = 0x8a6a42;
    wood = 'Adobe';
  } else if (ground === 'ice' || id === 'ice') {
    house = 'Snow shelter';
    style = 'snow';
    wall = 0xe4eef4;
    roof = 0xc5d5e0;
    wood = 'Snow';
  } else if (ground === 'rock' || id === 'volcanic' || id === 'bare_rock') {
    house = 'Stone hut';
    style = 'stone';
    wall = 0x7a756c;
    roof = 0x5c5852;
    wood = 'Stone';
  } else {
    wood = 'Timber';
  }
  const garden = ground === 'sand' ? 'Desert garden' : ground === 'ice' ? 'Cold frame' : 'Garden';
  return {wood, house, style, wall, roof, garden, form, source: timber};
}

function createGroundHomestead(opts) {
  const T = opts.T, scene = opts.scene, cam = opts.cam, canvas = opts.canvas;
  const mats = homesteadMaterials(opts.flora, opts.composition);
  const pieces = [];
  const obstacles = [];
  let open = false, pending = null;
  const ray = new T.Raycaster();
  const ghost = new T.Mesh(new T.BoxGeometry(1, 1, 1), new T.MeshBasicMaterial({color: 0xf2e2b8, transparent: true, opacity: 0.28, depthWrite: false}));
  ghost.visible = false;
  scene.add(ghost);

  const root = opts.root || document.getElementById('ground');
  const toggle = document.getElementById('ghome') || document.createElement('button');
  toggle.id = 'ghome';
  toggle.className = 'pill';
  toggle.type = 'button';
  toggle.textContent = 'Homestead';
  const panel = document.createElement('div');
  panel.id = 'ghomestead';
  panel.hidden = true;
  const note = document.createElement('div');
  note.className = 'note';
  note.textContent = mats.source
    ? 'The trees here are mostly ' + mats.source.toLowerCase() + '.'
    : 'No timber trees here, so building uses ' + mats.wood.toLowerCase() + '.';
  panel.append(note);
  const actions = [
    {id: 'house', label: mats.house},
    {id: 'garden', label: mats.garden},
    {id: 'well', label: 'Well'},
    {id: 'fence', label: 'Fence'},
    {id: 'woodpile', label: mats.source ? 'Wood pile' : mats.wood + ' pile'},
    {id: 'fire', label: 'Fire pit'}
  ];
  const buttons = actions.map(a => {
    const b = document.createElement('button');
    b.className = 'pill';
    b.type = 'button';
    b.textContent = a.label;
    b.onclick = () => choose(a.id);
    panel.append(b);
    return b;
  });
  if (!toggle.parentNode) root.append(toggle);
  root.append(panel);

  function setOpen(on) {
    open = !!on;
    panel.hidden = !open;
    toggle.setAttribute('aria-pressed', open ? 'true' : 'false');
    toggle.textContent = open ? 'Homestead open' : 'Homestead';
    if (!open) { pending = null; ghost.visible = false; }
    paint();
  }
  function paint() {
    buttons.forEach((b, i) => b.classList.toggle('on', pending === actions[i].id));
  }
  function choose(id) {
    pending = pending === id ? null : id;
    paint();
    if (opts.say) opts.say(pending ? 'Look at the ground and tap to place the ' + labelOf(pending).toLowerCase() + '.' : '');
  }
  function labelOf(id) {
    const a = actions.find(x => x.id === id);
    return a ? a.label : id;
  }
  toggle.onclick = () => setOpen(!open);

  function aim() {
    ray.setFromCamera(new T.Vector2(0, 0), cam);
    ray.far = 12;
    const hit = opts.ground ? ray.intersectObject(opts.ground, false)[0] : null;
    if (!hit) return null;
    return hit.point;
  }
  function clearSpot(x, z, radius) {
    if (Math.abs(x) > opts.lim - 2 || Math.abs(z) > opts.lim - 2) return false;
    if (opts.wet(x, z)) return false;
    for (const p of pieces) {
      if (Math.hypot(p.x - x, p.z - z) < p.radius + radius) return false;
    }
    return true;
  }
  function addMesh(group, geo, color, x, y, z, rx, ry, rz) {
    const mesh = new T.Mesh(geo, new T.MeshLambertMaterial({color}));
    mesh.position.set(x, y, z);
    if (rx) mesh.rotation.x = rx;
    if (ry) mesh.rotation.y = ry;
    if (rz) mesh.rotation.z = rz;
    group.add(mesh);
    return mesh;
  }
  function buildHouse(group, y) {
    const wall = mats.wall, roof = mats.roof;
    if (mats.style === 'logs') {
      for (let i = 0; i < 5; i++) {
        const yy = y + 0.22 + i * 0.38;
        addMesh(group, new T.CylinderGeometry(0.18, 0.18, 4.2, 7), wall, 0, yy, -1.6, 0, 0, Math.PI / 2);
        addMesh(group, new T.CylinderGeometry(0.18, 0.18, 1.5, 7), wall, -1.35, yy, 1.6, 0, 0, Math.PI / 2);
        addMesh(group, new T.CylinderGeometry(0.18, 0.18, 1.5, 7), wall, 1.35, yy, 1.6, 0, 0, Math.PI / 2);
        addMesh(group, new T.CylinderGeometry(0.18, 0.18, 3.2, 7), wall, -2.1, yy, 0, Math.PI / 2, 0, 0);
        addMesh(group, new T.CylinderGeometry(0.18, 0.18, 3.2, 7), wall, 2.1, yy, 0, Math.PI / 2, 0, 0);
      }
    } else {
      addMesh(group, new T.BoxGeometry(4.2, 2.1, 0.28), wall, 0, y + 1.05, -1.6);
      addMesh(group, new T.BoxGeometry(1.55, 2.1, 0.28), wall, -1.32, y + 1.05, 1.6);
      addMesh(group, new T.BoxGeometry(1.55, 2.1, 0.28), wall, 1.32, y + 1.05, 1.6);
      addMesh(group, new T.BoxGeometry(0.28, 2.1, 3.2), wall, -2.1, y + 1.05, 0);
      addMesh(group, new T.BoxGeometry(0.28, 2.1, 3.2), wall, 2.1, y + 1.05, 0);
    }
    addMesh(group, new T.BoxGeometry(0.9, 1.6, 0.12), 0x3a2718, 0, y + 0.8, 1.72);
    if (mats.style === 'thatch' || mats.style === 'logs' || mats.style === 'timber') {
      addMesh(group, new T.BoxGeometry(4.8, 0.14, 2.5), roof, 0, y + 2.7, -0.95, 0.62, 0, 0);
      addMesh(group, new T.BoxGeometry(4.8, 0.14, 2.5), roof, 0, y + 2.7, 0.95, -0.62, 0, 0);
      addMesh(group, new T.BoxGeometry(4.9, 0.16, 0.18), roof, 0, y + 3.35, 0);
      const gable = new T.Shape();
      gable.moveTo(-1.7, 0); gable.lineTo(1.7, 0); gable.lineTo(0, 1.15); gable.closePath();
      const gableGeo = new T.ShapeGeometry(gable);
      addMesh(group, gableGeo, mats.wall, 0, y + 2.05, 1.62);
      addMesh(group, gableGeo.clone(), mats.wall, 0, y + 2.05, -1.62, 0, Math.PI, 0);
    } else {
      addMesh(group, new T.BoxGeometry(4.6, 0.28, 3.6), roof, 0, y + 2.25, 0);
    }
  }
  function buildGarden(group, y) {
    addMesh(group, new T.BoxGeometry(3.4, 0.16, 2.2), 0x5a4030, 0, y + 0.08, 0);
    const leaf = mats.form === 'palm' || (opts.composition && Math.abs(opts.lat || 0) < 23.5) ? 0x3f8a38 : 0x4f8a32;
    for (let r = 0; r < 3; r++) for (let c = 0; c < 5; c++) {
      addMesh(group, new T.SphereGeometry(0.16, 6, 5), leaf, -1.2 + c * 0.6, y + 0.28, -0.6 + r * 0.6);
    }
  }
  function buildWell(group, y) {
    addMesh(group, new T.CylinderGeometry(0.72, 0.78, 0.7, 12), 0x7a756c, 0, y + 0.35, 0);
    addMesh(group, new T.CylinderGeometry(0.48, 0.48, 0.08, 12), 0x1c3c4c, 0, y + 0.62, 0);
    addMesh(group, new T.CylinderGeometry(0.07, 0.07, 1.5, 6), mats.wall, -0.7, y + 1.15, 0);
    addMesh(group, new T.CylinderGeometry(0.07, 0.07, 1.5, 6), mats.wall, 0.7, y + 1.15, 0);
    addMesh(group, new T.BoxGeometry(1.7, 0.1, 0.12), mats.wall, 0, y + 1.9, 0);
  }
  function buildFence(group, y) {
    for (let i = 0; i < 5; i++) addMesh(group, new T.BoxGeometry(0.12, 1.1, 0.12), mats.wall, -2 + i, y + 0.55, 0);
    addMesh(group, new T.BoxGeometry(4.2, 0.1, 0.08), mats.wall, 0, y + 0.85, 0);
    addMesh(group, new T.BoxGeometry(4.2, 0.1, 0.08), mats.wall, 0, y + 0.45, 0);
  }
  function buildPile(group, y) {
    for (let i = 0; i < 6; i++) {
      const row = i < 3 ? 0 : 1;
      addMesh(group, new T.CylinderGeometry(0.16, 0.16, 1.5, 7), mats.wall, -0.4 + (i % 3) * 0.4, y + 0.18 + row * 0.32, 0, 0, 0, Math.PI / 2);
    }
  }
  function buildFire(group, y) {
    for (let i = 0; i < 8; i++) {
      const a = i / 8 * Math.PI * 2;
      addMesh(group, new T.DodecahedronGeometry(0.16, 0), 0x6e675e, Math.cos(a) * 0.55, y + 0.12, Math.sin(a) * 0.55);
    }
    addMesh(group, new T.ConeGeometry(0.22, 0.45, 6), 0xe07030, 0, y + 0.32, 0);
  }

  const makers = {house: buildHouse, garden: buildGarden, well: buildWell, fence: buildFence, woodpile: buildPile, fire: buildFire};
  const sizes = {house: {radius: 2.6, halfX: 2.3, halfZ: 1.9, top: 3.1}, garden: {radius: 2.0, halfX: 1.7, halfZ: 1.1, top: 0.2}, well: {radius: 1.0, halfX: 0.85, halfZ: 0.85, top: 1.1}, fence: {radius: 2.3, halfX: 2.2, halfZ: 0.25, top: 1.1}, woodpile: {radius: 1.1, halfX: 0.9, halfZ: 0.4, top: 0.7}, fire: {radius: 0.9, halfX: 0.7, halfZ: 0.7, top: 0.4}};

  function placeAt(kind, x, z) {
    const size = sizes[kind];
    if (!size || !makers[kind]) return false;
    if (!clearSpot(x, z, size.radius)) return false;
    const y = opts.hAt(x, z);
    const group = new T.Group();
    group.position.set(x, 0, z);
    makers[kind](group, y);
    scene.add(group);
    const rec = {kind, x, z, y, radius: size.radius, group, label: labelOf(kind)};
    pieces.push(rec);
    if (kind !== 'garden' && kind !== 'fire') {
      obstacles.push({kind: 'homestead', x, z, halfX: size.halfX, halfZ: size.halfZ, half: Math.max(size.halfX, size.halfZ), top: y + size.top, group});
    }
    return rec;
  }
  function placeAimed() {
    if (!open || !pending) return false;
    const p = aim();
    if (!p) return false;
    const rec = placeAt(pending, p.x, p.z);
    if (!rec) {
      if (opts.say) opts.say('That spot is wet, crowded, or too close to the edge.');
      return false;
    }
    const said = pending === 'well' ? 'Well dug beside the ' + mats.wood.toLowerCase() + ' homestead.'
      : pending === 'garden' ? rec.label + ' planted.'
      : pending === 'fire' ? 'Fire pit laid with local stone.'
      : rec.label + ' built with ' + mats.wood.toLowerCase() + ' from here.';
    if (opts.say) opts.say(said);
    pending = null;
    ghost.visible = false;
    paint();
    return true;
  }
  function frame() {
    if (!open || !pending) { ghost.visible = false; return; }
    const p = aim();
    if (!p) { ghost.visible = false; return; }
    const size = sizes[pending];
    ghost.visible = true;
    ghost.scale.set(size.halfX * 2, Math.max(0.4, size.top), size.halfZ * 2);
    ghost.position.set(p.x, opts.hAt(p.x, p.z) + Math.max(0.4, size.top) / 2, p.z);
  }

  setOpen(false);
  return {
    mats, pieces, obstacles, actions,
    get on() { return open; },
    get pending() { return pending; },
    setOpen, choose, placeAimed, placeAt, frame,
    dispose() {
      for (const p of pieces) {
        scene.remove(p.group);
        p.group.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
      }
      pieces.length = 0;
      scene.remove(ghost);
      ghost.geometry.dispose();
      ghost.material.dispose();
      panel.remove();
      toggle.onclick = null;
      toggle.textContent = 'Homestead';
      toggle.setAttribute('aria-pressed', 'false');
    }
  };
}
