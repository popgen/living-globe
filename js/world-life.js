// Life layer for the drawn ground view: animals, rooted plants, shore life, and pickup.
// The world itself — terrain, trees, shrubs, grass, lakes, water, and wind — does not live here.
// Another app can load the ground view without this file. Life then stays off.
// Turn the layer off with ?life=0 or the Life button. Default is on.

const WorldLife = {
  on: true,
  read() {
    const q = new URLSearchParams(location.search);
    if (q.get('life') === '0') this.on = false;
    else if (q.get('life') === '1') this.on = true;
    else {
      try { this.on = localStorage.getItem('living-globe-life') !== '0'; } catch (e) { this.on = true; }
    }
    this.paint();
    return this.on;
  },
  enabled() { return this.on; },
  set(on) {
    this.on = !!on;
    try { localStorage.setItem('living-globe-life', this.on ? '1' : '0'); } catch (e) {}
    const url = new URL(location.href);
    if (this.on) url.searchParams.delete('life');
    else url.searchParams.set('life', '0');
    history.replaceState(null, '', url);
    this.paint();
    if (typeof G !== 'undefined' && G.run && typeof exitGround === 'function' && typeof enterGround === 'function') {
      const lat = G.lat, lng = G.lng;
      exitGround();
      enterGround(lat, lng);
    }
  },
  paint() {
    for (const id of ['b-life', 'glife']) {
      const b = document.getElementById(id);
      if (!b) continue;
      b.setAttribute('aria-pressed', this.on ? 'true' : 'false');
      b.textContent = this.on ? 'Life' : 'Life off';
    }
  }
};

function createWorldLife(opts) {
  const T = opts.T, scene = opts.scene;
  const critters = [];
  const pickup = typeof createGroundPickup === 'function' ? createGroundPickup({
    T, scene, hAt: opts.hAt, wet: opts.wet, lim: opts.lim, composition: opts.composition, start: opts.start
  }) : null;
  const clearShore = opts.shore && Math.abs(opts.lat + 6.7) < .01 && Math.abs(opts.lng + 76.222) < .01 && typeof shoreLife === 'function'
    ? shoreLife(scene, opts.P, opts.hAt, opts.wet, opts.token, opts.crowns) : null;
  const KIND = {
    Aves: [12, 1.3, [2.5, 10], 'fly'], Mammalia: [5, 1.7, [.9, .9], 'roam'], Reptilia: [4, .8, [.45, .45], 'roam'], Amphibia: [4, .5, [.3, .3], 'still'],
    Insecta: [10, .45, [.8, 2.2], 'buzz'], Arachnida: [3, .4, [.4, 1.2], 'still'], Plantae: [14, 1.6, [.85, .85], 'still'], Fungi: [3, .5, [.3, .3], 'still'],
    Mollusca: [2, .4, [.25, .25], 'still'], Actinopterygii: [8, .9, [.15, .15], 'swim']
  };

  function drawGrowingPlant(x, tint) {
    const g = tint || [62, 110, 48];
    x.clearRect(0, 0, 256, 256);
    x.strokeStyle = `rgb(${g[0] * 0.55 | 0},${g[1] * 0.6 | 0},${g[2] * 0.45 | 0})`;
    x.lineWidth = 10; x.lineCap = 'round';
    x.beginPath(); x.moveTo(128, 252); x.quadraticCurveTo(116, 160, 132, 36); x.stroke();
    for (let i = 0; i < 11; i++) {
      const y = 228 - i * 17, side = i % 2 ? 1 : -1, len = 48 + (i % 3) * 12;
      x.fillStyle = `rgb(${Math.min(255, g[0] + i * 4)},${Math.min(255, g[1] + 8)},${g[2]})`;
      x.beginPath();
      x.moveTo(128, y);
      x.quadraticCurveTo(128 + side * len * 0.6, y - 16, 128 + side * len, y - 4);
      x.quadraticCurveTo(128 + side * len * 0.45, y + 10, 128, y + 6);
      x.fill();
    }
  }
  function photoTint(im, fallback) {
    if (!im) return fallback;
    try {
      const c = document.createElement('canvas'); c.width = c.height = 24;
      const x = c.getContext('2d', {willReadFrequently: true});
      x.drawImage(im, 0, 0, 24, 24);
      const d = x.getImageData(0, 0, 24, 24).data; let r = 0, g = 0, b = 0, n = 0;
      for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
      return [r / n, g / n, b / n];
    } catch (e) { return fallback; }
  }
  function drawCreature(x, kind, tint) {
    const src = tint || [70, 78, 62];
    const g = [Math.min(120, src[0] * 0.55 + 28), Math.min(130, src[1] * 0.55 + 32), Math.min(100, src[2] * 0.5 + 22)];
    const fill = `rgb(${g[0] | 0},${g[1] | 0},${g[2] | 0})`;
    const dark = `rgb(${g[0] * 0.55 | 0},${g[1] * 0.55 | 0},${g[2] * 0.55 | 0})`;
    x.clearRect(0, 0, 256, 256);
    x.fillStyle = fill;
    if (kind === 'Aves') {
      x.beginPath(); x.ellipse(112, 148, 62, 30, -0.15, 0, 6.283); x.fill();
      x.beginPath(); x.ellipse(168, 124, 22, 18, 0, 0, 6.283); x.fill();
      x.fillStyle = dark; x.beginPath(); x.moveTo(58, 150); x.lineTo(12, 118); x.lineTo(70, 168); x.fill();
      x.beginPath(); x.moveTo(96, 138); x.quadraticCurveTo(118, 62, 196, 96); x.quadraticCurveTo(140, 118, 100, 156); x.fill();
    } else if (kind === 'Actinopterygii') {
      x.beginPath(); x.ellipse(124, 150, 58, 22, 0, 0, 6.283); x.fill();
      x.fillStyle = dark; x.beginPath(); x.moveTo(176, 150); x.lineTo(214, 128); x.lineTo(214, 172); x.fill();
    } else if (kind === 'Insecta' || kind === 'Arachnida') {
      x.beginPath(); x.ellipse(128, 150, 28, 16, 0, 0, 6.283); x.fill();
      x.strokeStyle = dark; x.lineWidth = 3;
      for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(128, 150); x.lineTo(128 + s * (28 + i * 8), 132 + i * 16); x.stroke(); }
    } else {
      x.beginPath(); x.ellipse(120, 168, 52, 26, 0, 0, 6.283); x.fill();
      x.beginPath(); x.ellipse(168, 146, 20, 16, 0, 0, 6.283); x.fill();
      x.fillStyle = dark;
      x.fillRect(92, 186, 8, 28); x.fillRect(140, 186, 8, 28);
    }
  }
  function cutoutTexture(t, im) {
    const c = document.createElement('canvas'); c.width = c.height = 256;
    const x = c.getContext('2d', {willReadFrequently: true});
    const kind = t.iconic_taxon_name || '';
    const plant = kind === 'Plantae' || kind === 'Fungi';
    const tint = photoTint(im, plant ? [62, 110, 48] : [78, 74, 64]);
    if (plant) drawGrowingPlant(x, [Math.min(150, tint[0] * 0.7 + 30), Math.min(180, tint[1] * 0.75 + 40), Math.min(100, tint[2] * 0.6 + 16)]);
    else drawCreature(x, kind, tint);
    const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace; return tex;
  }
  function mountSprite(sp, mode) {
    const grounded = mode !== 'fly' && mode !== 'buzz';
    sp.center.set(0.5, grounded ? 0 : 0.5);
    sp.material.transparent = true;
    sp.material.alphaTest = 0.18;
    sp.material.depthWrite = false;
  }
  function place(needWet) {
    const P = opts.P;
    for (let k = 0; k < 60; k++) {
      const a = P.yaw + Math.PI + (Math.random() - .5) * 2.6, r = 8 + Math.random() * (needWet ? 140 : 90);
      const x = P.x - Math.sin(a) * -r, z = P.z - Math.cos(a) * -r;
      if (Math.abs(x) < opts.lim && Math.abs(z) < opts.lim && opts.wet(x, z) === needWet) return [x, z];
    }
    return null;
  }
  function addSprite(taxon, mode, x, z, size, item, photoUrl) {
    const sp = new T.Sprite(new T.SpriteMaterial({map: cutoutTexture(taxon, null), fog: true}));
    mountSprite(sp, mode);
    const grounded = mode !== 'fly' && mode !== 'buzz';
    const plant = taxon.iconic_taxon_name === 'Plantae' || taxon.iconic_taxon_name === 'Fungi';
    const c = {sp, it: item, mode, hx: x, hz: z, lift: grounded ? 0 : KIND[taxon.iconic_taxon_name][2][0], ph: Math.random() * 6.283, r: mode === 'fly' ? 3 + Math.random() * 4 : 1 + Math.random(), sz: size};
    sp.scale.set(size * 1.15, size * (plant ? 1.8 : 1.25), 1);
    sp.userData = c; scene.add(sp); critters.push(c);
    if (grounded && typeof contactShadowMesh === 'function') { c.shadow = contactShadowMesh(T, size * 0.45); scene.add(c.shadow); }
    if (photoUrl) gimg(photoUrl).then(im => { if (opts.token === G.token) { sp.material.map = cutoutTexture(taxon, im); sp.material.needsUpdate = true; } }).catch(() => {});
    return c;
  }

  async function populateReal() {
    const r = await fetch(`https://api.inaturalist.org/v1/observations?lat=${opts.lat.toFixed(4)}&lng=${opts.lng.toFixed(4)}&radius=3&photos=true&geo=true&quality_grade=research&per_page=200&order_by=votes&locale=en`);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const res = (await r.json()).results || []; if (opts.token !== G.token) return 0;
    const cand = [];
    for (const o of res) {
      const t = o.taxon || {}, K = KIND[t.iconic_taxon_name], g = o.geojson && o.geojson.coordinates;
      if (!K || !g || o.obscured || opts.treeIds.has(t.id)) continue;
      const ph = (o.photos || []).find(p => /inaturalist-open-data/.test(p.url || '')); if (!ph) continue;
      const ox = ((g[0] + 180) / 360 * opts.n - opts.tx) * 256, oy = ((1 - Math.asinh(Math.tan(g[1] * Math.PI / 180)) / Math.PI) / 2 * opts.n - opts.ty) * 256;
      const x = (ox / (opts.S - 1) - .5) * opts.size, z = (oy / (opts.S - 1) - .5) * opts.size;
      if (Math.abs(x) > opts.lim || Math.abs(z) > opts.lim) continue;
      cand.push({o, t, K, x, z, u: ph.url.replace('/square.', '/medium.'), d: Math.hypot(x - opts.P.x, z - opts.P.z)});
    }
    cand.sort((a, b) => a.d - b.d); const per = {}; let made = 0;
    for (const c of cand) {
      if (made >= 140) break; per[c.t.id] = (per[c.t.id] || 0) + 1; if (per[c.t.id] > 3) continue;
      let w = opts.wet(c.x, c.z); let mode = c.K[3]; if (mode === 'swim' && !w) mode = 'still';
      if (w && mode !== 'swim' && mode !== 'fly' && mode !== 'buzz') {
        const dry = place(false); if (dry) { c.x = dry[0]; c.z = dry[1]; w = false; }
        mode = 'still';
      }
      addSprite(c.t, mode, c.x, c.z, c.K[1], {taxon: c.t, obs: c.o}, c.u);
      made++;
    }
    return made;
  }

  async function populate() {
    const base = `https://api.inaturalist.org/v1/observations/species_counts?lat=${opts.lat.toFixed(4)}&lng=${opts.lng.toFixed(4)}&quality_grade=research&locale=en`;
    const get = async q => { const r = await fetch(base + q); if (!r.ok) throw new Error('HTTP ' + r.status); return (await r.json()).results || []; };
    let all = [];
    for (const km of [15, 60]) {
      const [a, f] = await Promise.all([get(`&radius=${km}&per_page=120`), get(`&radius=${km}&per_page=12&iconic_taxa=Actinopterygii`)]);
      all = a.concat(f); if (a.length > 15) break;
    }
    if (opts.token !== G.token) return;
    const seen = new Set(), count = {}, shown = []; let made = 0;
    for (const it of all) {
      const t = it.taxon || {}, K = KIND[t.iconic_taxon_name]; if (!K || seen.has(t.id) || opts.treeIds.has(t.id)) continue; seen.add(t.id);
      count[t.iconic_taxon_name] = (count[t.iconic_taxon_name] || 0) + 1; if (count[t.iconic_taxon_name] > K[0]) continue;
      const xy = place(K[3] === 'swim'); if (!xy) continue;
      const c = addSprite(t, K[3], xy[0], xy[1], K[1], it, null);
      shown.push([t, c.sp]); made++;
    }
    openPhotos(shown.map(e => e[0])).then(urls => shown.forEach(([t, sp]) => {
      const u = urls[t.id]; if (u) gimg(u).then(im => { if (opts.token === G.token) { sp.material.map = cutoutTexture(t, im); sp.material.needsUpdate = true; } }).catch(() => {});
    }));
    gmsg(made ? '' : 'No recorded wildlife near here yet, so the scene is empty of animals.');
  }

  function start() {
    if (opts.composition.wildlife === false) { gmsg('Ground here is ' + opts.composition.label + '.'); return; }
    populateReal().then(k => { if (opts.token !== G.token) return; if (k >= 8) { gmsg(''); if (G.dbg) G.dbg.real = k; return; } return populate(); })
      .catch(() => populate()).catch(() => gmsg('Could not reach the species database, so no wildlife is shown. The terrain is real.'));
  }

  function frame(t, dt, P) {
    for (const c of critters) {
      const dx = c.hx - P.x, dz = c.hz - P.z, d = Math.hypot(dx, dz);
      if ((c.mode === 'fly' || c.mode === 'roam') && d < 6 && !c.flee) {
        const a = Math.atan2(dz, dx) + (Math.random() - .5), tx2 = c.hx + Math.cos(a) * 28, tz2 = c.hz + Math.sin(a) * 28;
        if (Math.abs(tx2) < opts.lim && Math.abs(tz2) < opts.lim && !opts.wet(tx2, tz2)) c.flee = [tx2, tz2];
      }
      if (c.flee) { const ex = c.flee[0] - c.hx, ez = c.flee[1] - c.hz, e = Math.hypot(ex, ez), st = 14 * dt; if (e < st) c.flee = null; else { c.hx += ex / e * st; c.hz += ez / e * st; } }
      let x = c.hx, z = c.hz, y = c.lift;
      if (c.mode === 'fly') { x += Math.cos(t * .5 + c.ph) * c.r; z += Math.sin(t * .5 + c.ph) * c.r; y += Math.sin(t * 1.3 + c.ph) * .8; }
      else if (c.mode === 'buzz') { x += Math.sin(t * 2.3 + c.ph) * .8; z += Math.cos(t * 1.9 + c.ph) * .8; y += Math.sin(t * 5 + c.ph) * .15; }
      else if (c.mode === 'roam') { x += Math.cos(t * .12 + c.ph) * c.r; z += Math.sin(t * .12 + c.ph) * c.r; }
      else if (c.mode === 'swim') { x += Math.cos(t * .3 + c.ph) * c.r; z += Math.sin(t * .3 + c.ph) * c.r; y += Math.sin(t * 2 + c.ph) * .08; if (!opts.wet(x, z)) { x = c.hx; z = c.hz; } }
      const grounded = c.mode !== 'fly' && c.mode !== 'buzz';
      const swimY = c.mode === 'swim' ? 0.28 : 0.02;
      c.sp.position.set(x, opts.hAt(x, z) + (grounded ? swimY : y + c.sz * .1), z);
      if (c.shadow) c.shadow.position.set(x - 0.06, opts.hAt(x, z) + (opts.wet(x, z) ? 0.34 : 0.04), z + 0.04);
      if (opts.sd && opts.satOK && c.sp.material) {
        const X = Math.max(0, Math.min(opts.SS - 1, Math.round((x / opts.size + .5) * (opts.SS - 1))));
        const Y = Math.max(0, Math.min(opts.SS - 1, Math.round((z / opts.size + .5) * (opts.SS - 1))));
        const p = (Y * opts.SS + X) * 4, lum = (opts.sd[p] + opts.sd[p + 1] + opts.sd[p + 2]) / 3;
        const lift = Math.max(0.86, Math.min(1.06, 0.78 + lum / 420));
        c.sp.material.color.setRGB(lift, lift * (opts.sd[p + 1] > opts.sd[p] ? 1.01 : 0.99), lift * 0.98);
      }
    }
  }

  function dispose() {
    for (const c of critters) {
      scene.remove(c.sp);
      if (c.sp.material.map) c.sp.material.map.dispose();
      c.sp.material.dispose();
      if (c.shadow) { scene.remove(c.shadow); if (c.shadow.material.map) c.shadow.material.map.dispose(); c.shadow.material.dispose(); c.shadow.geometry.dispose(); }
    }
    critters.length = 0;
    pickup?.dispose();
    clearShore?.();
  }

  return {critters, pickup, start, frame, dispose};
}

if (typeof window !== 'undefined') {
  window.WorldLife = WorldLife;
  window.createWorldLife = createWorldLife;
  const boot = () => {
    WorldLife.read();
    for (const id of ['b-life', 'glife']) {
      const b = document.getElementById(id);
      if (b) b.onclick = () => WorldLife.set(!WorldLife.on);
    }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
}
