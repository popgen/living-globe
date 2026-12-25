// Pick up a bit of local ground cover and open a macro photo from Wikimedia Commons.
// What you can pick follows the Stand here terrain composition.

function pickupKind(composition) {
  const c = composition || {};
  if (c.id === 'volcanic' || c.id === 'bare_rock' || c.ground === 'rock') return {kind:'rock', label:'piece of rock', query:'volcanic basalt rock close up'};
  if (c.vegetation === 'grass' || c.id === 'grassland' || c.id === 'savanna' || c.id === 'wetland') return {kind:'grass', label:'blade of grass', query:'grass blade macro photograph'};
  if (c.ground === 'sand' || c.id === 'desert') return {kind:'sand', label:'handful of sand', query:'sand grains macro photograph'};
  if (c.ground === 'ice' || c.id === 'ice') return {kind:'ice', label:'piece of ice', query:'ice crystal macro photograph'};
  if (c.id === 'tundra' || c.vegetation === 'low') return {kind:'lichen', label:'piece of lichen', query:'lichen macro photograph'};
  if (c.vegetation === 'forest' || c.vegetation === 'dense') return {kind:'moss', label:'tuft of moss', query:'moss macro photograph'};
  return {kind:'soil', label:'bit of soil', query:'soil macro photograph'};
}

const MACRO_FALLBACK = {
  grass: 'File:Grass blades with water droplets, Parque Florestal de Monsanto, Lisbon, Portugal (approx. GPS location) julesvernex2.jpg',
  rock: 'File:Basalt.jpg',
  sand: 'File:Sand.jpg',
  ice: 'File:Ice crystals.jpg',
  lichen: 'File:Lichen.jpg',
  moss: 'File:Moss.jpg',
  soil: 'File:Soil.jpg'
};

function photoFromPages(pages, query) {
  for (const p of pages) {
    const info = (p.imageinfo || [])[0];
    if (!info) continue;
    const src = info.thumburl || info.url;
    if (!src) continue;
    const meta = info.extmetadata || {};
    const artist = meta.Artist && meta.Artist.value ? String(meta.Artist.value).replace(/<[^>]+>/g, '') : 'Wikimedia Commons';
    return {src, title: (p.title || query).replace(/^File:/, ''), page: info.descriptionurl || ('https://commons.wikimedia.org/wiki/' + encodeURIComponent(p.title || '')), artist};
  }
  return null;
}

async function commonsJson(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error('HTTP ' + r.status);
  return r.json();
}

async function lookupMacroPhoto(query, kind) {
  const search = 'https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=' +
    encodeURIComponent(query) + '&gsrnamespace=6&gsrlimit=8&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=1000&format=json&origin=*';
  for (let i = 0; i < 2; i++) {
    try {
      const j = await commonsJson(search);
      const hit = photoFromPages(Object.values((j.query && j.query.pages) || {}), query);
      if (hit) return hit;
    } catch (e) {}
  }
  const file = MACRO_FALLBACK[kind] || MACRO_FALLBACK.rock;
  const byTitle = 'https://commons.wikimedia.org/w/api.php?action=query&titles=' + encodeURIComponent(file) +
    '&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=1000&format=json&origin=*';
  const j = await commonsJson(byTitle);
  return photoFromPages(Object.values((j.query && j.query.pages) || {}), file);
}

function createGroundPickup(opts) {
  const T = opts.T, scene = opts.scene, kind = pickupKind(opts.composition);
  const items = [];
  const color = {grass:0x6f9a3a, rock:0x6a6560, sand:0xc2a36b, ice:0xdde7ee, lichen:0x8a9a62, moss:0x3f6b38, soil:0x6b5340}[kind.kind] || 0x888888;
  for (let i = 0, n = 0; i < 70 && n < 16; i++) {
    const a = Math.random() * 6.283, r = 2.2 + Math.random() * 28;
    const x = opts.start.x + Math.cos(a) * r, z = opts.start.z + Math.sin(a) * r;
    if (Math.abs(x) > opts.lim || Math.abs(z) > opts.lim || opts.wet(x, z)) continue;
    const mesh = new T.Mesh(new T.SphereGeometry(kind.kind === 'grass' ? 0.08 : 0.12, 6, 5), new T.MeshLambertMaterial({color}));
    if (kind.kind === 'grass') mesh.scale.set(0.35, 1.6, 0.35);
    mesh.position.set(x, opts.hAt(x, z) + 0.12, z);
    mesh.userData.pickup = kind;
    scene.add(mesh);
    items.push(mesh); n++;
  }

  function nearest(P) {
    let best = null, bestD = 2.4;
    for (const m of items) {
      if (!m.visible) continue;
      const d = Math.hypot(m.position.x - P.x, m.position.z - P.z);
      if (d < bestD) { bestD = d; best = m; }
    }
    return best;
  }

  async function openMacro(item) {
    const box = document.getElementById('gmacro');
    if (!box || !item) return;
    item.visible = false;
    box.hidden = false;
    box.replaceChildren();
    const title = document.createElement('h2'); title.textContent = 'Looking closely at a ' + kind.label;
    const status = document.createElement('p'); status.textContent = 'Finding a real close-up photo…';
    const close = document.createElement('button'); close.className = 'pill'; close.textContent = 'Put it down';
    close.onclick = () => { box.hidden = true; box.replaceChildren(); };
    box.append(title, status, close);
    try {
      const photo = await lookupMacroPhoto(kind.query, kind.kind);
      if (!photo) { status.textContent = 'No close-up photo came back for ' + kind.label + '.'; return; }
      const img = document.createElement('img'); img.src = photo.src; img.alt = photo.title;
      const cap = document.createElement('p');
      const link = document.createElement('a'); link.href = photo.page; link.target = '_blank'; link.rel = 'noopener';
      link.textContent = photo.title + ' · ' + photo.artist;
      cap.append(link);
      status.replaceWith(img);
      box.insertBefore(cap, close);
    } catch (e) {
      status.textContent = 'The close-up photo could not be loaded just now.';
    }
  }

  function dispose() {
    for (const m of items) { scene.remove(m); m.geometry.dispose(); m.material.dispose(); }
    const box = document.getElementById('gmacro'); if (box) { box.hidden = true; box.replaceChildren(); }
  }

  return {kind, items, nearest, openMacro, dispose};
}
