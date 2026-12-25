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
async function localPlantPhotoUrls(lat, lng) {
  const byTaxon = {};
  try {
    const r = await fetch(`https://api.inaturalist.org/v1/observations?iconic_taxa=Plantae&lat=${lat.toFixed(4)}&lng=${lng.toFixed(4)}&radius=30&photos=true&quality_grade=research&per_page=200&order_by=votes&locale=en`);
    if (!r.ok) return byTaxon;
    for (const o of (await r.json()).results || []) {
      const id = o.taxon && o.taxon.id; if (!id) continue;
      for (const p of o.photos || []) {
        const u = p.url || '';
        if (!/inaturalist-open-data/.test(u)) continue;
        (byTaxon[id] = byTaxon[id] || []).push(u.replace('/square.', '/medium.'));
      }
    }
  } catch (e) {}
  return byTaxon;
}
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
  const local = await localPlantPhotoUrls(lat, lng);
  await Promise.race([Promise.allSettled(all.map(async s => {
    const id = s.it.taxon.id, candidates = [];
    for (const u of (local[id] || []).concat(urls[id] || [])) if (u && !candidates.includes(u)) candidates.push(u);
    let best = null, bestScore = -1;
    for (const u of candidates.slice(0, 5)) {
      try {
        const im = await gimg(u), score = foliageScore(im, s.form);
        if (score > bestScore) { best = im; bestScore = score; }
      } catch (e) {}
    }
    if (best) { s.img = best; s.color = foliageColor(best, s.color); s.photo = true; }
  })), new Promise(r => setTimeout(r, 14000))]);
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
  const cyl = (r0, r1, h) => { const g = new T.CylinderGeometry(r0, r1, h, 12); g.translate(0, h/2, 0); return g; };
  const cone = (r, h, y) => { const g = new T.ConeGeometry(r, h, 14); g.translate(0, y, 0); return g; };
  const blob = (x, y, z, sx, sy, sz, s) => { const g = new T.IcosahedronGeometry(1, 2), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const a = p.getX(i), b = p.getY(i), c = p.getZ(i), k = 1 + .16 * Math.sin(a*4.2 + s) * Math.cos(b*3.4 + s*1.7) + .08 * Math.sin(c*6.1 + s*2.4); p.setXYZ(i, a*k*sx + x, b*k*sy + y, c*k*sz + z); }
    g.computeVertexNormals();
    const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 2.2, u.getY(i) * 1.6); return g; };
  const frond = (ang, tilt, len) => {
    const g = new T.PlaneGeometry(len * 0.5, len, 1, 8); g.translate(0, len/2, 0);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const y = p.getY(i), t = y / len, x0 = p.getX(i); p.setX(i, x0 * (1 - t * 0.22)); p.setZ(i, y * y * 1.15); p.setY(i, y - Math.abs(x0) * 0.35); }
    g.rotateX(tilt); g.rotateY(ang); g.translate(0, .88, 0); g.computeVertexNormals(); return g;
  };
  const fr = [];
  for (let i = 0; i < 11; i++) fr.push(frond(i * 0.571, .58 + (i % 3) * .12, .62));
  for (let i = 0; i < 8; i++) fr.push(frond(i * 0.785 + .28, .18, .46));
  return {
    tropical:{trunk:cyl(.014,.028,.68), crown:gmerge([blob(0,.8,0,.24,.11,.24,1), blob(.14,.74,.03,.13,.08,.13,2), blob(-.13,.75,.08,.13,.08,.13,3), blob(.02,.73,-.14,.13,.07,.13,4)]), h:[18,38], bark:0x6b5a48, cards:leafCards(0,.78,0,.42,.30,.42,110,.16,7), photoCards:leafCards(0,.78,0,.44,.30,.44,42,.22,7)},
    round:{trunk:cyl(.024,.042,.48), crown:gmerge([blob(0,.7,0,.20,.20,.20,1), blob(.12,.60,.02,.12,.12,.12,2), blob(-.11,.61,.07,.12,.12,.12,3)]), h:[9,22], bark:0x5b4a3a, cards:leafCards(0,.66,0,.36,.36,.36,110,.16,11), photoCards:leafCards(0,.66,0,.38,.36,.38,40,.20,11)},
    conifer:{trunk:cyl(.018,.032,.32), crown:gmerge([cone(.22,.40,.40), cone(.17,.34,.62), cone(.11,.28,.82)]), h:[12,30], bark:0x4d3b2e, needles:true, photoCards:leafCards(0,.62,0,.26,.34,.26,28,.18,3)},
    palm:{trunk:cyl(.012,.022,.87), crown:gmerge(fr), h:[9,20], bark:0x7d7466, two:true},
    shrub:{trunk:cyl(.018,.028,.28), crown:gmerge([blob(0,.52,0,.34,.28,.34,1), blob(.2,.4,.06,.22,.18,.22,2), blob(-.18,.42,-.06,.22,.18,.22,3)]), h:[1.5,4], bark:0x5b4a3a, cards:leafCards(0,.48,0,.5,.4,.5,36,.2,13), photoCards:leafCards(0,.48,0,.50,.40,.50,18,.20,13)}
  };
}
function leafTexture() {
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d');
  x.fillStyle = '#6f8a58'; x.fillRect(0, 0, S, S);
  for (let i = 0; i < 900; i++) {
    const px = Math.random() * S, py = Math.random() * S, ang = Math.random() * 6.283;
    const len = 10 + Math.random() * 16, wid = 4 + Math.random() * 6;
    const v = 110 + Math.random() * 90 | 0;
    x.save(); x.translate(px, py); x.rotate(ang);
    x.fillStyle = `rgb(${v * 0.72 | 0},${v},${v * 0.55 | 0})`;
    x.beginPath(); x.ellipse(0, 0, wid, len, 0, 0, 6.283); x.fill();
    x.strokeStyle = `rgba(30,40,24,${0.25 + Math.random() * 0.25})`; x.lineWidth = 1;
    x.beginPath(); x.moveTo(0, -len * 0.7); x.lineTo(0, len * 0.7); x.stroke();
    x.restore();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function palmFrondTexture() {
  const W = 256, H = 512, c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d'); x.clearRect(0, 0, W, H);
  x.strokeStyle = '#7d9a42'; x.lineWidth = 4; x.lineCap = 'round';
  x.beginPath(); x.moveTo(W / 2, H - 6); x.quadraticCurveTo(W / 2 + 4, H * 0.45, W / 2, 8); x.stroke();
  for (let i = 0; i < 38; i++) {
    const t = i / 37, y = H - 18 - t * (H - 34), reach = (1 - t * 0.7) * 112 + 12, droop = 12 + t * 30;
    for (const side of [-1, 1]) {
      const shade = 112 + ((i * 13 + side * 7) % 48);
      x.fillStyle = `rgb(${shade * 0.44 | 0},${shade + 18},${shade * 0.28 | 0})`;
      x.beginPath();
      x.moveTo(W / 2 + side * 2, y);
      x.quadraticCurveTo(W / 2 + side * reach * 0.55, y + droop * 0.2 - 1.5, W / 2 + side * reach, y + droop);
      x.quadraticCurveTo(W / 2 + side * reach * 0.5, y + droop * 0.55 + 2.2, W / 2 + side * 2, y + 3.2);
      x.fill();
    }
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; return tex;
}
function needleTexture() {
  const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d');
  x.fillStyle = '#3d5340'; x.fillRect(0, 0, S, S);
  for (let i = 0; i < 1400; i++) {
    const px = Math.random() * S, py = Math.random() * S, ang = -0.6 + Math.random() * 1.2;
    x.save(); x.translate(px, py); x.rotate(ang);
    x.strokeStyle = `rgb(${40 + Math.random() * 30 | 0},${70 + Math.random() * 50 | 0},${40 + Math.random() * 24 | 0})`;
    x.lineWidth = 1.2; x.beginPath(); x.moveTo(0, 0); x.lineTo(0, 8 + Math.random() * 10); x.stroke();
    x.restore();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function groundDetail() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#a0a0a0'; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 5000; i++) { const v = 90 + Math.random() * 150 | 0; x.fillStyle = `rgb(${v},${v},${v})`; const px = Math.random()*256, py = Math.random()*256; x.fillRect(px, py, 1 + Math.random()*2, 1 + Math.random()*5); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// ---------- Photo-textured foliage, grass, sky, water ----------
function plantPixel(r, g, b) {
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  if (b > r + 18 && b > g + 8 && b > 90) return false;
  if (max > 185 && max - min < 40) return false;
  if (max - min < 16 && max > 120) return false;
  if (g > r * 0.92 && g > b * 1.02 && g > 35) return true;
  if (r > 50 && r > b * 1.15 && g > b * 0.9 && r < 190 && g < 170 && Math.abs(r - g) < 55) return true;
  return false;
}
function plantCutout(im) {
  const W = 384, H = Math.max(64, Math.round(384 * im.height / Math.max(1, im.width)));
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d', {willReadFrequently: true});
  x.drawImage(im, 0, 0, W, H);
  const img = x.getImageData(0, 0, W, H), d = img.data;
  let plant = 0, minX = W, minY = H, maxX = 0, maxY = 0;
  for (let y = 0; y < H; y++) for (let px = 0; px < W; px++) {
    const i = (y * W + px) * 4, keep = plantPixel(d[i], d[i + 1], d[i + 2]);
    if (keep) { plant++; if (px < minX) minX = px; if (y < minY) minY = y; if (px > maxX) maxX = px; if (y > maxY) maxY = y; }
    else d[i + 3] = 0;
  }
  x.putImageData(img, 0, 0);
  const ratio = plant / (W * H);
  const cover = plant ? ((maxX - minX + 1) * (maxY - minY + 1)) / (W * H) : 0;
  const patches = [];
  const pw = 48, ph = 48;
  for (let y = 0; y <= H - ph; y += 16) for (let px = 0; px <= W - pw; px += 16) {
    let n = 0, green = 0;
    for (let yy = 0; yy < ph; yy += 2) for (let xx = 0; xx < pw; xx += 2) {
      const i = ((y + yy) * W + (px + xx)) * 4;
      if (d[i + 3] > 0) { n++; if (d[i + 1] > d[i] * 0.95 && d[i + 1] > d[i + 2]) green++; }
    }
    const dens = n / ((pw / 2) * (ph / 2));
    if (dens > 0.42 && green > n * 0.55) patches.push({x: px, y, dens});
  }
  return {canvas: c, ratio, cover, patches, box: [minX, minY, Math.max(1, maxX - minX + 1), Math.max(1, maxY - minY + 1)]};
}
function wholePlant(cut) {
  const fill = cut.ratio / Math.max(0.01, cut.cover);
  return cut.cover > 0.2 && cut.ratio > 0.1 && fill < 0.78 && cut.box[3] > cut.canvas.height * 0.35;
}
function foliageScore(im, form) {
  try {
    const cut = plantCutout(im);
    if (cut.ratio < 0.08 || cut.patches.length < 6) return cut.ratio * 0.2;
    let score = Math.min(1, cut.patches.length / 180) * 0.45 + cut.ratio * 0.25 + Math.min(1, cut.cover) * 0.15;
    if (wholePlant(cut)) score += form === 'palm' ? 0.35 : 0.18;
    return score;
  } catch (e) { return 0; }
}
function stampFoliage(x, cut, count, size) {
  const src = cut.patches;
  if (!src.length) return false;
  for (let i = 0; i < count; i++) {
    const p = src[(Math.random() * src.length) | 0];
    const sw = size * (0.75 + Math.random() * 0.4), sh = size * (0.75 + Math.random() * 0.4);
    const sx = Math.min(cut.canvas.width - sw, p.x + Math.random() * 10);
    const sy = Math.min(cut.canvas.height - sh, p.y + Math.random() * 10);
    const a = Math.random() * 6.283, rad = Math.pow(Math.random(), 0.62) * 205;
    x.save(); x.translate(256 + Math.cos(a) * rad, 256 + Math.sin(a) * rad); x.rotate(Math.random() * 6.283);
    x.drawImage(cut.canvas, sx, sy, sw, sh, -sw * 0.6, -sh * 0.6, sw * 1.2, sh * 1.2);
    x.restore();
  }
  return true;
}
function photoCrownTexture(im, base, form) {
  if (!im) return leafCluster(null, base);
  let cut;
  try { cut = plantCutout(im); } catch (e) { return leafCluster(im, base); }
  if (cut.ratio < 0.08 || cut.patches.length < 8) return leafCluster(im, base);
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S;
  const x = c.getContext('2d');
  stampFoliage(x, cut, form === 'palm' ? 180 : 160, form === 'conifer' ? 36 : 72);
  x.globalCompositeOperation = 'source-atop';
  const lit = x.createLinearGradient(80, 30, 430, 490);
  lit.addColorStop(0, 'rgba(255,248,210,0.14)');
  lit.addColorStop(0.45, 'rgba(255,255,255,0)');
  lit.addColorStop(1, 'rgba(8,22,10,0.26)');
  x.fillStyle = lit; x.fillRect(0, 0, S, S);
  x.globalCompositeOperation = 'destination-in';
  const fade = x.createRadialGradient(256, 256, 118, 256, 256, 236);
  fade.addColorStop(0, 'rgba(255,255,255,1)');
  fade.addColorStop(0.72, 'rgba(255,255,255,0.92)');
  fade.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = fade; x.fillRect(0, 0, S, S);
  x.globalCompositeOperation = 'source-over';
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  t.userData = {real: true, photo: true, mode: 'stamp'};
  return t;
}
function photoLeafCard(im) {
  if (!im) return null;
  let cut;
  try { cut = plantCutout(im); } catch (e) { return null; }
  if (cut.ratio < 0.06) return null;
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S;
  const x = c.getContext('2d');
  if (cut.patches.length >= 6) stampFoliage(x, cut, 22, 118);
  else {
    const [bx, by, bw, bh] = cut.box, scale = Math.min(460 / bw, 460 / bh);
    x.drawImage(cut.canvas, bx, by, bw, bh, (S - bw * scale) / 2, (S - bh * scale) / 2, bw * scale, bh * scale);
  }
  x.globalCompositeOperation = 'destination-in';
  const fade = x.createRadialGradient(256, 256, 150, 256, 256, 248);
  fade.addColorStop(0, 'rgba(255,255,255,1)');
  fade.addColorStop(0.78, 'rgba(255,255,255,0.9)');
  fade.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = fade; x.fillRect(0, 0, S, S);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  t.userData = {real: true, photo: true, mode: 'leaf'};
  return t;
}
function palmFrondFromPhoto(im) {
  if (!im) return palmFrondTexture();
  let cut;
  try { cut = plantCutout(im); } catch (e) { return palmFrondTexture(); }
  if (cut.ratio < 0.08 || cut.patches.length < 8) return palmFrondTexture();
  const W = 256, H = 512, c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d');
  for (let i = 0; i < 90; i++) {
    const p = cut.patches[(Math.random() * cut.patches.length) | 0];
    const sw = 54 + Math.random() * 36, sh = 54 + Math.random() * 36;
    const sx = Math.min(cut.canvas.width - sw, p.x);
    const sy = Math.min(cut.canvas.height - sh, p.y);
    x.drawImage(cut.canvas, sx, sy, sw, sh, Math.random() * W - 20, Math.random() * H - 20, sw * 1.3, sh * 1.3);
  }
  x.globalCompositeOperation = 'destination-in';
  x.drawImage(palmFrondTexture().image, 0, 0, W, H);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.userData = {real: true, photo: true};
  return t;
}
function leafCluster(im, base) {
  const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d', {willReadFrequently: true});
  const hs = {}; base.getHSL(hs);
  let real = false, tint = null;
  if (im) { try {
    const s = Math.min(im.width, im.height) * .7; x.drawImage(im, (im.width - s) / 2, (im.height - s) / 2, s, s, 0, 0, 32, 32);
    const d = x.getImageData(0, 0, 32, 32).data; let r = 0, g = 0, b = 0, k = 0;
    for (let i = 0; i < d.length; i += 4) if (d[i+1] > d[i] * .95 && d[i+1] > d[i+2] * 1.05) { r += d[i]; g += d[i+1]; b += d[i+2]; k++; }
    if (k > 40) { tint = [r / k, g / k, b / k]; real = true; }
  } catch (e) {} }
  x.clearRect(0, 0, S, S);
  for (let i = 0; i < 520; i++) {
    const a = Math.random() * 6.283, rad = Math.pow(Math.random(), 0.65) * 210;
    const px = 256 + Math.cos(a) * rad, py = 256 + Math.sin(a) * rad;
    const len = 14 + Math.random() * 22, wid = 6 + Math.random() * 8;
    x.save(); x.translate(px, py); x.rotate(Math.random() * 6.283);
    if (tint) { const lift = Math.max(1, 96 / Math.max(40, tint[1])); x.fillStyle = `rgb(${Math.min(255, tint[0] * lift * (0.9 + Math.random() * 0.45)) | 0},${Math.min(255, tint[1] * lift * (0.95 + Math.random() * 0.4)) | 0},${Math.min(255, tint[2] * lift * (0.8 + Math.random() * 0.4)) | 0})`; }
    else x.fillStyle = `hsl(${hs.h * 360 + (Math.random() - .5) * 22},${Math.min(68, hs.s * 100 + 6)}%,${34 + Math.random() * 18}%)`;
    x.beginPath();
    x.moveTo(0, -len);
    x.bezierCurveTo(wid, -len * 0.35, wid * 0.75, len * 0.35, 0, len * 0.85);
    x.bezierCurveTo(-wid * 0.75, len * 0.35, -wid, -len * 0.35, 0, -len);
    x.fill();
    x.strokeStyle = 'rgba(24,40,18,.28)'; x.lineWidth = 1;
    x.beginPath(); x.moveTo(0, -len * 0.75); x.lineTo(0, len * 0.55); x.stroke();
    x.restore();
  }
  x.globalCompositeOperation = 'source-atop';
  const lit = x.createLinearGradient(80, 30, 430, 490);
  lit.addColorStop(0, 'rgba(255,248,210,0.22)');
  lit.addColorStop(0.42, 'rgba(255,255,255,0)');
  lit.addColorStop(1, 'rgba(8,22,10,0.42)');
  x.fillStyle = lit; x.fillRect(0, 0, S, S);
  const bowl = x.createRadialGradient(256, 256, 30, 256, 256, 230);
  bowl.addColorStop(0, 'rgba(6,18,8,0.38)');
  bowl.addColorStop(0.55, 'rgba(6,18,8,0.08)');
  bowl.addColorStop(1, 'rgba(230,240,180,0.16)');
  x.fillStyle = bowl; x.fillRect(0, 0, S, S);
  x.globalCompositeOperation = 'destination-in';
  x.fillStyle = '#fff';
  x.beginPath();
  for (let i = 0; i < 18; i++) {
    const a = i / 18 * 6.283, r = 168 + Math.sin(i * 2.3) * 28 + Math.cos(i * 1.7) * 16;
    const px = 256 + Math.cos(a) * r, py = 256 + Math.sin(a) * r;
    if (i === 0) x.moveTo(px, py); else x.lineTo(px, py);
  }
  x.closePath(); x.fill();
  x.globalCompositeOperation = 'source-over';
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.userData = {real}; return t;
}
function leafCards(cx, cy, cz, rx, ry, rz, n, sz, seed) {
  const gs = []; let s = seed; const rnd = () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
  const bent = (w, h) => {
    const g = new THREE.PlaneGeometry(w, h, 3, 3), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, -(x * x + y * y) * 7.5); }
    g.computeVertexNormals();
    return g;
  };
  for (let i = 0; i < n; i++) {
    const w = sz * (.9 + rnd() * .5), h = sz * (.95 + rnd() * .45);
    const yaw = rnd() * 6.283, tilt = (rnd() - .5) * 0.7, roll = (rnd() - .5) * 0.5;
    const th = rnd() * 6.283, ph = Math.acos(2 * rnd() - 1), r = .5 + rnd() * .58;
    const px = cx + rx * r * Math.sin(ph) * Math.cos(th);
    const py = cy + ry * r * Math.cos(ph) - rnd() * ry * 0.25;
    const pz = cz + rz * r * Math.sin(ph) * Math.sin(th);
    for (const cross of [0, 1.05 + rnd() * 0.35]) {
      const g = bent(w, h);
      g.rotateY(cross); g.rotateX(tilt); g.rotateZ(roll); g.rotateY(yaw);
      g.translate(px, py, pz);
      gs.push(g);
    }
  }
  return gmerge(gs);
}
function barkTexture() {
  const c = document.createElement('canvas'); c.width = 128; c.height = 512; const x = c.getContext('2d');
  x.fillStyle = '#8d8174'; x.fillRect(0, 0, 128, 512);
  for (let i = 0; i < 90; i++) {
    const v = 70 + Math.random() * 80 | 0;
    x.strokeStyle = `rgb(${v},${v * 0.9 | 0},${v * 0.75 | 0})`;
    x.lineWidth = 1 + Math.random() * 2.4;
    const px = Math.random() * 128;
    x.beginPath(); x.moveTo(px, 0);
    for (let y = 0; y < 512; y += 28) x.lineTo(px + Math.sin(y * 0.04 + i) * 4, y);
    x.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 3); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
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
