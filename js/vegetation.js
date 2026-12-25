// Plant classification, tree shapes and procedural textures for the ground view. Owner: Claude (visuals and wildlife).
// ---------- Species-informed vegetation ----------
const FAM = { palm:[48867], conifer:[47562,47374,49382,70279,47556],
  tree:[47852,49155,47567,58321,50998,48809,51816,53724,48874,48377,48165,54497,53548,47733,48877,50899,62970,49585,62825,60337,68691,64517,62890,49663,53581,71506,53781,70248,57279],
  tropTree:[47122,48797,50623,51885], shrub:[47693,48889,133387], skip:[47434,47903] };
const RX_PALM = /\bpalms?\b/i, RX_CON = /\b(pine|fir|spruce|cedar|cypress|juniper|larch|hemlock|redwood|sequoia|yew)s?\b/i,
  RX_TREE = /\b(tree|oak|maple|birch|willow|poplar|aspen|cottonwood|fig|ceiba|kapok|mahogany|acacia|eucalyptus|elm|beech|alder|walnut|hickory|cecropia|balsa|mango|guava|cacao|teak|ebony|baobab|mangrove|laurel|magnolia|sycamore|chestnut|linden|olive|locust|mesquite)s?\b/i,
  RX_SHRUB = /\b(shrub|bush)\b/i;
function plantForm(t, tropical) {
  const a = t.ancestor_ids || [], has = l => l.some(id => a.includes(id)), nm = t.preferred_common_name || '';
  if (has(FAM.skip)) return null;
  if (has(FAM.palm) || RX_PALM.test(nm)) return 'palm';
  if (has(FAM.conifer) || RX_CON.test(nm)) return 'conifer';
  if (has(FAM.tree) || RX_TREE.test(nm) || (tropical && has(FAM.tropTree))) return tropical ? 'tropical' : 'round';
  if (has(FAM.shrub) || RX_SHRUB.test(nm)) return 'shrub';
  return null;
}
// iNaturalist serves only openly licensed photos in a way 3D graphics can use; find one per species
async function openPhotos(taxa) {
  const out = {}, need = [];
  for (const t of taxa) { const u = t.default_photo && (t.default_photo.medium_url || t.default_photo.square_url); if (u && u.includes('inaturalist-open-data')) out[t.id] = u; else if (t.id) need.push(t.id); }
  for (let i = 0; i < need.length && i < 90; i += 30) {
    try { const j = await (await fetch('https://api.inaturalist.org/v1/taxa/' + need.slice(i, i + 30).join(','))).json();
      for (const t of j.results || []) { const p = (t.taxon_photos || []).map(x => x.photo).find(p => p && /inaturalist-open-data/.test(p.medium_url || '')); if (p) out[t.id] = p.medium_url; }
    } catch (e) {}
  }
  return out;
}
function foliageColor(im, fallback) {
  try { const c = document.createElement('canvas'); c.width = c.height = 24; const x = c.getContext('2d'); x.drawImage(im, 0, 0, 24, 24);
    const d = x.getImageData(0, 0, 24, 24).data; let r = 0, g = 0, b = 0, k = 0;
    for (let i = 0; i < d.length; i += 4) if (d[i+1] > d[i] * .95 && d[i+1] > d[i+2] * 1.05) { r += d[i]; g += d[i+1]; b += d[i+2]; k++; }
    if (k < 30) return fallback;
    const col = new THREE.Color().setRGB(r/k/255, g/k/255, b/k/255, THREE.SRGBColorSpace), h = {}; col.getHSL(h);
    return col.setHSL(Math.min(.42, Math.max(.17, h.h)), Math.min(.7, Math.max(.3, h.s)), Math.min(.5, Math.max(.24, h.l)));
  } catch (e) { return fallback; }
}
const FORM_COLOR = {tropical:0x2f6b2a, round:0x4a7a35, conifer:0x2a5238, palm:0x4f8a3a, shrub:0x5a8440};
async function floraFor(lat, lng) {
  const tropical = Math.abs(lat) < 23.5; let trees = [], shrubs = [];
  for (const km of [25, 90]) {
    const r = await fetch(`https://api.inaturalist.org/v1/observations/species_counts?iconic_taxa=Plantae&lat=${lat.toFixed(4)}&lng=${lng.toFixed(4)}&radius=${km}&quality_grade=research&per_page=200&locale=en`);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    trees = []; shrubs = [];
    for (const it of (await r.json()).results || []) { const f = plantForm(it.taxon || {}, tropical); if (f) (f === 'shrub' ? shrubs : trees).push({it, form: f, w: Math.sqrt(it.count), color: new THREE.Color(FORM_COLOR[f])}); }
    if (trees.length >= 4) break;
  }
  trees = trees.slice(0, 25); shrubs = shrubs.slice(0, 8);
  const all = trees.concat(shrubs), urls = await openPhotos(all.map(s => s.it.taxon));
  await Promise.race([Promise.allSettled(all.map(async s => { const u = urls[s.it.taxon.id]; if (u) { s.img = await gimg(u); s.color = foliageColor(s.img, s.color); } })), new Promise(r => setTimeout(r, 6000))]);
  return {trees, shrubs};
}
function gmerge(list) {
  let n = 0; list = list.map(g => g.index ? g.toNonIndexed() : g); list.forEach(g => n += g.attributes.position.count);
  const P = new Float32Array(n*3), Nn = new Float32Array(n*3), U = new Float32Array(n*2); let o = 0;
  for (const g of list) { P.set(g.attributes.position.array, o*3); Nn.set(g.attributes.normal.array, o*3); U.set(g.attributes.uv.array, o*2); o += g.attributes.position.count; }
  const m = new THREE.BufferGeometry();
  m.setAttribute('position', new THREE.BufferAttribute(P, 3)); m.setAttribute('normal', new THREE.BufferAttribute(Nn, 3)); m.setAttribute('uv', new THREE.BufferAttribute(U, 2));
  return m;
}
function treeForms() {
  const T = THREE;
  const cyl = (r0, r1, h) => { const g = new T.CylinderGeometry(r0, r1, h, 7); g.translate(0, h/2, 0); return g; };
  const cone = (r, h, y) => { const g = new T.ConeGeometry(r, h, 9); g.translate(0, y, 0); return g; };
  const blob = (x, y, z, sx, sy, sz, s) => { const g = new T.IcosahedronGeometry(1, 1), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const a = p.getX(i), b = p.getY(i), c = p.getZ(i), k = 1 + .2 * Math.sin(a*5 + s) * Math.cos(b*4 + s*2) + .1 * Math.sin(c*7 + s*3); p.setXYZ(i, a*k*sx + x, b*k*sy + y, c*k*sz + z); }
    const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 3, u.getY(i) * 2); return g; };
  const frond = (ang, tilt, len) => { const g = new T.PlaneGeometry(.085, len, 1, 5); g.translate(0, len/2, 0); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setZ(i, y * y * 1.6); }
    g.rotateX(tilt); g.rotateY(ang); g.translate(0, .86, 0); g.computeVertexNormals(); return g; };
  const fr = []; for (let i = 0; i < 8; i++) fr.push(frond(i * .785, .85, .36)); for (let i = 0; i < 5; i++) fr.push(frond(i * 1.257 + .4, .35, .28));
  return {
    tropical:{trunk:cyl(.012,.026,.68), crown:gmerge([blob(0,.8,0,.34,.15,.34,1), blob(.2,.72,.05,.2,.11,.2,2), blob(-.18,.73,.12,.2,.1,.2,3), blob(.02,.71,-.22,.2,.1,.2,4), blob(-.05,.7,.2,.17,.09,.17,5)]), h:[18,38], bark:0x6b5a48, cards:leafCards(0,.78,0,.36,.15,.36,36,.2,7)},
    round:{trunk:cyl(.022,.04,.48), crown:gmerge([blob(0,.7,0,.28,.28,.28,1), blob(.17,.58,.04,.19,.18,.19,2), blob(-.15,.6,.1,.19,.17,.19,3), blob(0,.57,-.17,.18,.17,.18,4)]), h:[9,22], bark:0x5b4a3a, cards:leafCards(0,.66,0,.3,.28,.3,36,.2,11)},
    conifer:{trunk:cyl(.018,.03,.3), crown:gmerge([cone(.24,.42,.42), cone(.18,.36,.64), cone(.11,.3,.85)]), h:[12,30], bark:0x4d3b2e},
    palm:{trunk:cyl(.011,.02,.87), crown:gmerge(fr), h:[9,20], bark:0x7d7466, two:true},
    shrub:{trunk:cyl(.02,.03,.3), crown:gmerge([blob(0,.55,0,.5,.42,.5,1), blob(.3,.4,.1,.35,.3,.35,2), blob(-.28,.42,-.1,.35,.3,.35,3)]), h:[1.5,4], bark:0x5b4a3a, cards:leafCards(0,.5,0,.55,.42,.55,22,.42,13)}
  };
}
function leafTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#6f6f6f'; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1500; i++) { const v = 110 + Math.random() * 145 | 0; x.fillStyle = `rgb(${v},${v},${v})`; x.beginPath(); x.ellipse(Math.random()*256, Math.random()*256, 3 + Math.random()*5, 1.5 + Math.random()*2.5, Math.random()*3.14, 0, 6.283); x.fill(); }
  for (let i = 0; i < 260; i++) { x.fillStyle = 'rgba(20,20,20,.55)'; x.beginPath(); x.arc(Math.random()*256, Math.random()*256, 1 + Math.random()*3, 0, 6.283); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; return t;
}
function groundDetail() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#a0a0a0'; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 5000; i++) { const v = 90 + Math.random() * 150 | 0; x.fillStyle = `rgb(${v},${v},${v})`; const px = Math.random()*256, py = Math.random()*256; x.fillRect(px, py, 1 + Math.random()*2, 1 + Math.random()*5); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// ---------- Photo-textured foliage, grass, sky, water ----------
function leafCluster(im, base) {
  const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d', {willReadFrequently: true});
  const hs = {}; base.getHSL(hs);
  const paint = () => { x.fillStyle = `hsl(${hs.h*360},${hs.s*100}%,${hs.l*70}%)`; x.fillRect(0, 0, S, S);
    for (let i = 0; i < 1100; i++) { x.fillStyle = `hsl(${hs.h*360 + (Math.random()-.5)*16},${hs.s*100}%,${hs.l*100*(.55 + Math.random()*.9)}%)`; x.beginPath(); x.ellipse(Math.random()*S, Math.random()*S, 5 + Math.random()*8, 2 + Math.random()*3, Math.random()*3.14, 0, 6.283); x.fill(); } };
  let real = false;
  if (im) { try { const s = Math.min(im.width, im.height) * .8; x.drawImage(im, (im.width - s)/2, (im.height - s)/2, s, s, 0, 0, S, S);
      const d = x.getImageData(0, 0, S, S), a = d.data; let r = 0, g = 0, b = 0, k = 0;
      for (let i = 0; i < a.length; i += 4) if (a[i+1] > a[i]*.95 && a[i+1] > a[i+2]*1.05) { r += a[i]; g += a[i+1]; b += a[i+2]; k++; }
      if (k > S*S*.25) { r /= k; g /= k; b /= k; // keep the real leaves; repaint sky, flowers and bark in the plant's own green
        for (let i = 0; i < a.length; i += 4) if (!(a[i+1] > a[i]*.95 && a[i+1] > a[i+2]*1.05)) { const v = .55 + Math.random()*.6; a[i] = r*v; a[i+1] = g*v; a[i+2] = b*v; }
        x.putImageData(d, 0, 0); real = true; } } catch (e) {} }
  if (!real) paint();
  const m = document.createElement('canvas'); m.width = m.height = S; const mx = m.getContext('2d'); mx.fillStyle = '#fff';
  for (let i = 0; i < 80; i++) { const a = Math.random()*6.283, r = Math.sqrt(Math.random())*104; mx.beginPath(); mx.ellipse(128 + Math.cos(a)*r, 128 + Math.sin(a)*r, 13 + Math.random()*13, 5 + Math.random()*6, Math.random()*3.14, 0, 6.283); mx.fill(); }
  x.globalCompositeOperation = 'destination-in'; x.drawImage(m, 0, 0); x.globalCompositeOperation = 'source-over';
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.userData = {real}; return t;
}
function leafCards(cx, cy, cz, rx, ry, rz, n, sz, seed) {
  const gs = []; let s = seed; const rnd = () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
  for (let i = 0; i < n; i++) { const g = new THREE.PlaneGeometry(sz*(.8 + rnd()*.6), sz*(.8 + rnd()*.6)); g.rotateX((rnd() - .5)*1.8); g.rotateY(rnd()*6.283);
    const th = rnd()*6.283, ph = Math.acos(2*rnd() - 1), r = .9 + rnd()*.35; g.translate(cx + rx*r*Math.sin(ph)*Math.cos(th), cy + ry*r*Math.cos(ph), cz + rz*r*Math.sin(ph)*Math.sin(th)); gs.push(g); }
  const m = gmerge(gs), nn = m.attributes.normal; for (let i = 0; i < nn.count; i++) nn.setXYZ(i, 0, 1, 0); return m;
}
function barkTexture() {
  const c = document.createElement('canvas'); c.width = 64; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#b0b0b0'; x.fillRect(0, 0, 64, 256);
  for (let i = 0; i < 260; i++) { const v = 70 + Math.random()*150 | 0; x.fillStyle = `rgb(${v},${v},${v})`; x.fillRect(Math.random()*64, Math.random()*256, 1 + Math.random()*2, 8 + Math.random()*40); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 4); return t;
}
function grassTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  for (let i = 0; i < 46; i++) { const bx = 6 + Math.random()*116, h = 50 + Math.random()*74, lean = (Math.random() - .5)*34, v = 150 + Math.random()*105 | 0;
    x.strokeStyle = `rgb(${v},${v},${v})`; x.lineWidth = 2 + Math.random()*2.5; x.beginPath(); x.moveTo(bx, 128); x.quadraticCurveTo(bx + lean*.3, 128 - h*.6, bx + lean, 128 - h); x.stroke(); }
  return new THREE.CanvasTexture(c);
}
function waterNormals() {
  const S = 128, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'), d = x.createImageData(S, S), k = 6.283 / S;
  const h = (u, v) => Math.sin(k*(3*u + 2*v)) + .7*Math.sin(k*(5*u - 4*v) + 1) + .5*Math.sin(k*(9*v + u) + 2) + .35*Math.sin(k*(13*u + 7*v) + 4);
  for (let v = 0; v < S; v++) for (let u = 0; u < S; u++) { const dx = h(u+1, v) - h(u-1, v), dy = h(u, v+1) - h(u, v-1), l = Math.hypot(dx, dy, 2), p = (v*S + u)*4;
    d.data[p] = (-dx/l*.5 + .5)*255; d.data[p+1] = (-dy/l*.5 + .5)*255; d.data[p+2] = (2/l*.5 + .5)*255; d.data[p+3] = 255; }
  x.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(700, 700); return t;
}
function skyDome() {
  const g = new THREE.SphereGeometry(8500, 24, 14), p = g.attributes.position, col = new Float32Array(p.count*3), lo = new THREE.Color(0xd4e6f3), hi = new THREE.Color(0x3f7fc9), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const t = Math.pow(Math.max(0, p.getY(i)/8500), .55); c.copy(lo).lerp(hi, t); col[i*3] = c.r; col[i*3+1] = c.g; col[i*3+2] = c.b; }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial({vertexColors: true, side: THREE.BackSide, fog: false, depthWrite: false}));
}
