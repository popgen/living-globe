// Immersive place: one continuous, walkable stretch of real 360° photos with wildlife cut out from real photos moving through it.
// Owner: Claude (visuals and wildlife). Uses loadGoogle, mapsKey, svMeters, svDist, svClose and SV from js/streetview.js.
const PLACE = {name: 'Anhinga Trail', sub: 'Everglades National Park, Florida', lat: 25.3823, lng: -80.6094};
// Longest body dimension in metres, how it behaves, and how many to place
const KINDS = {
  'anhinga': [0.9, 'stand', 5], 'purple-gallinule': [0.33, 'stand', 4], 'cormorant': [0.8, 'stand', 4], 'great-blue-heron': [1.2, 'stand', 3],
  'great-egret': [1.0, 'stand', 3], 'green-heron': [0.45, 'stand', 3], 'black-vulture': [1.5, 'soar', 4], 'swallow-tailed-kite': [1.2, 'soar', 2],
  'white-ibis': [0.65, 'stand', 4], 'tricolored-heron': [0.65, 'stand', 2], 'wood-stork': [1.1, 'stand', 2], 'red-winged-blackbird': [0.22, 'stand', 3],
  'alligator': [2.6, 'bask', 8], 'red-bellied-cooter': [0.33, 'bask', 5], 'softshell-turtle': [0.45, 'bask', 3], 'brown-anole': [0.18, 'near', 2],
  'lubber-grasshopper': [0.08, 'near', 3], 'halloween-pennant': [0.07, 'dart', 2], 'white-peacock': [0.07, 'flutter', 4], 'eastern-pondhawk': [0.06, 'dart', 2], 'florida-gar': [0.6, 'bask', 0]
};
const IM = {actors: [], raf: 0, pano: null, mini: null, on: false};
const CAM_H = 2.2;   // height of the camera that took the panoramas, metres
const rnd = (a, b) => a + Math.random() * (b - a);

async function openPlace() {
  const key = await mapsKey();
  if (!key) { realPhotos(PLACE.lat, PLACE.lng); return; }
  svClose(); const run = SV.run;
  $('sv').hidden = false; $('sv').classList.add('place'); $('svkey').hidden = true; $('svbar').hidden = true;
  $('svmsg').textContent = 'Opening the ' + PLACE.name + '…'; $('svmsg').hidden = false; G.sv = [PLACE.lat, PLACE.lng];
  try {
    await loadGoogle(key);
    const {data} = await new google.maps.StreetViewService().getPanorama({location: {lat: PLACE.lat, lng: PLACE.lng}, radius: 300, preference: 'nearest', sources: ['google']});
    if (run !== SV.run) return;
    const pano = new google.maps.StreetViewPanorama($('svpano'), {pano: data.location.pano, pov: {heading: (data.links[0] || {heading: 0}).heading, pitch: 0}, zoom: 1,
      addressControl: false, fullscreenControl: false, showRoadLabels: false, zoomControl: false, panControl: false, motionTracking: false, clickToGo: true, linksControl: true});
    IM.pano = SV.pano = pano; IM.on = true;
    $('svmsg').hidden = true;
    $('svwhere').textContent = PLACE.name + ' · ' + PLACE.sub + '. Real 360° photos by Google' + (data.imageDate ? ', taken ' + data.imageDate : '') + '. Follow the arrows on the path to walk.';
    $('svcount').textContent = 'Bringing in the wildlife…'; $('svbar').hidden = false;
    miniMap(pano);
    const list = await (await fetch('assets/wildlife/manifest.json')).json();
    if (run !== SV.run) return;
    await castActors(list, data.location.latLng.lat(), data.location.latLng.lng());
    if (run !== SV.run) return;
    const kinds = new Set(IM.actors.map(a => a.m.common)).size;
    $('svcount').textContent = IM.actors.length + ' animals of ' + kinds + ' kinds, cut out from real photos taken here and placed where each kind has been recorded. Tap one.';
    cancelAnimationFrame(IM.raf); IM.raf = requestAnimationFrame(tick);
  } catch (e) { if (run === SV.run) { $('svmsg').textContent = 'Could not open the ' + PLACE.name + ' just now. Check the connection and try again.'; $('svmsg').hidden = false; } }
}

// Decide who appears and where. Ground animals stand at real sighting coordinates; flyers and insects move relative to you.
async function castActors(list, lat, lng) {
  IM.actors = []; $('svfx').replaceChildren();
  const byTaxon = {}; for (const m of list) (byTaxon[m.taxon_id] = byTaxon[m.taxon_id] || []).push(m);
  let spots = {};
  try { const ids = Object.keys(byTaxon).join(',');
    const r = await fetch(`https://api.inaturalist.org/v1/observations?taxon_id=${ids}&lat=${lat.toFixed(5)}&lng=${lng.toFixed(5)}&radius=0.9&geo=true&acc_below=40&quality_grade=research&per_page=200&order_by=random`);
    if (r.ok) for (const o of (await r.json()).results || []) { const g = o.geojson && o.geojson.coordinates, t = o.taxon || {}; if (!g || o.obscured) continue;
      const id = (t.ancestor_ids || []).concat(t.id).reverse().find(x => byTaxon[x]); if (id) (spots[id] = spots[id] || []).push({lat: g[1], lng: g[0], uri: o.uri}); }
  } catch (e) {}
  for (const m of list) {
    const slug = m.id.replace(/-2$/, ''), K = KINDS[slug]; if (!K) continue;
    let mode = K[1]; const n = Math.max(1, Math.round(K[2] / byTaxon[m.taxon_id].length));
    if (m.pose === 'flying' && mode !== 'soar') mode = 'fly'; if (mode === 'soar' && m.pose !== 'flying') mode = 'stand';
    for (let i = 0; i < n && K[2] > 0; i++) {
      const el = document.createElement('img'); el.src = 'assets/wildlife/' + m.file; el.alt = m.common; el.draggable = false; el.className = 'fx';
      const a = {m, el, mode, len: K[0], ph: Math.random() * 6.283, flip: Math.random() < .5 ? 1 : -1};
      if (mode === 'stand' || mode === 'bask') { const s = (spots[m.taxon_id] || []).splice(0, 1)[0];
        if (s) { a.lat = s.lat; a.lng = s.lng; a.real = true; }
        else { const b = Math.random() * 6.283, d = rnd(14, 70); a.lat = lat + d * Math.cos(b) / 110570; a.lng = lng + d * Math.sin(b) / (111320 * Math.cos(lat * Math.PI / 180)); }
        a.h = 0; }
      else if (mode === 'soar') { a.h0 = Math.random() * 360; a.d = rnd(40, 70); a.len *= 1.5; }
      else if (mode === 'fly') { a.len *= 1.5; a.next = performance.now() / 1000 + rnd(2, 14) + i * 9; }
      else { a.h0 = Math.random() * 360; a.d = rnd(1.8, 4.5); }   // near, dart, flutter: close to you
      el.onclick = e => { e.stopPropagation(); showActor(a); };
      $('svfx').append(el); IM.actors.push(a);
    }
  }
}

function tick(now) {
  if (!IM.on || !IM.pano) return; IM.raf = requestAnimationFrame(tick);
  const pano = IM.pano, pos = pano.getPosition(); if (!pos) return;
  const pov = pano.getPov(), zoom = pano.getZoom() || 1, box = $('svfx'), W = box.clientWidth, H = box.clientHeight;
  const f = (W / 2) / Math.tan(90 / Math.pow(2, zoom) * Math.PI / 180), t = now / 1000;
  const Hh = pov.heading * Math.PI / 180, Pp = pov.pitch * Math.PI / 180, here = [pos.lat(), pos.lng()];
  for (const a of IM.actors) {
    let hd, pt, d, rot = 0, sx = 1, sy = 1, anchor = 1, face = a.flip;
    if (a.mode === 'stand' || a.mode === 'bask') { const r = svMeters(here, [a.lat, a.lng]); d = Math.max(r[0], 4); hd = r[1]; pt = Math.atan2(a.h - CAM_H, d);
      sy = 1 + .012 * Math.sin(t * 1.3 + a.ph); if (a.mode === 'stand') rot = 1.2 * Math.sin(t * .6 + a.ph); }
    else if (a.mode === 'soar') { d = a.d; hd = (a.h0 + 28 * Math.sin(t * .06 + a.ph) + t * .4) * Math.PI / 180; pt = (34 + 9 * Math.sin(t * .045 + a.ph)) * Math.PI / 180; rot = 14 * Math.sin(t * .08 + a.ph); anchor = .5; face = Math.cos(t * .06 + a.ph) > 0 ? 1 : -1; }
    else if (a.mode === 'fly') {
      if (a.t0 === undefined) { if (t < a.next) { a.el.style.display = 'none'; continue; } a.dir = Math.random() < .5 ? 1 : -1; a.hs = pov.heading - a.dir * rnd(75, 100); a.t0 = t; a.p0 = rnd(7, 20); a.d = rnd(28, 60); a.rate = rnd(9, 15); }
      const el = t - a.t0, off = a.dir * a.rate * el; if (Math.abs(off) > 200) { a.t0 = undefined; a.next = t + rnd(8, 30); a.el.style.display = 'none'; continue; }
      d = a.d; hd = (a.hs + off) * Math.PI / 180; pt = (a.p0 + 1.5 * Math.sin(el * .9)) * Math.PI / 180; sy = 1 + .1 * Math.sin(el * 9); anchor = .5; face = a.dir; }
    else { d = a.d; anchor = a.mode === 'near' ? 1 : .5;
      if (a.mode === 'near') { hd = a.h0 * Math.PI / 180; pt = Math.atan2(-CAM_H, d); const hop = Math.max(0, Math.sin(t * .5 + a.ph) - .96) * 25; pt += hop * .02; }
      else if (a.mode === 'flutter') { hd = (a.h0 + 40 * Math.sin(t * .23 + a.ph) + 12 * Math.sin(t * 1.1)) * Math.PI / 180; pt = (-12 + 9 * Math.sin(t * .37 + a.ph) + 3 * Math.sin(t * 2.3)) * Math.PI / 180; sx = .25 + .75 * Math.abs(Math.sin(t * 11 + a.ph)); face = Math.cos(t * .23 + a.ph) > 0 ? 1 : -1; }
      else { const k = Math.floor(t / 2.4 + a.ph), q = n => { const v = Math.sin(k * 12.9898 + n * 78.233 + a.ph) * 43758.5453; return v - Math.floor(v); }; hd = (a.h0 + 70 * q(1) - 35) * Math.PI / 180; pt = (-14 + 14 * q(2)) * Math.PI / 180; rot = 3 * Math.sin(t * 30); } }
    // camera space
    const x = Math.sin(hd) * Math.cos(pt), y = Math.sin(pt), z = Math.cos(hd) * Math.cos(pt);
    const xr = x * Math.cos(Hh) - z * Math.sin(Hh), zr = x * Math.sin(Hh) + z * Math.cos(Hh), yc = y * Math.cos(Pp) - zr * Math.sin(Pp), zc = y * Math.sin(Pp) + zr * Math.cos(Pp);
    const px = f * a.len / d * (a.len < .12 ? 1.6 : 1);
    if (zc <= .05 || px < 7 || d > 190) { a.el.style.display = 'none'; continue; }
    const X = W / 2 + f * xr / zc, Y = H / 2 - f * yc / zc, sc = px / Math.max(a.m.w, a.m.h), w = a.m.w * sc, h = a.m.h * sc;
    if (X < -w || X > W + w || Y < -h || Y > H + h) { a.el.style.display = 'none'; continue; }
    const want = a.m.faces === 'front' ? 1 : (a.m.faces === 'left' ? -1 : 1) * face;   // flip so the animal faces the way it moves
    a.el.style.display = ''; a.el.style.width = w + 'px'; a.el.style.height = h + 'px'; a.el.style.zIndex = Math.round(100000 / d);
    a.el.style.transform = `translate(${X - w / 2}px,${Y - h * anchor}px) rotate(${rot}deg) scale(${sx * want},${sy})`;
  }
  if (IM.mini && IM.arrow) IM.arrow.style.transform = `rotate(${pov.heading}deg)`;
}

function showActor(a) {
  const m = a.m, d = $('svcard'), r = svMeters([IM.pano.getPosition().lat(), IM.pano.getPosition().lng()], [a.lat || 0, a.lng || 0]);
  const h = document.createElement('h2'); h.textContent = m.common;
  const s = document.createElement('div'); s.className = 's'; s.textContent = m.sci;
  const k = document.createElement('div'); k.textContent = a.real ? 'Placed where one was recorded, ' + svDist(r[0]) + ' from you.' : (a.mode === 'stand' || a.mode === 'bask') ? 'Recorded on this trail. This one is placed at a made-up spot.' : 'Recorded on this trail. Its movement here is animated, not filmed.';
  const c = document.createElement('div'); c.className = 'credit'; c.textContent = 'Cut out from a real photo: ' + m.attribution;
  const kids = [h, s, k, c];
  if (/^https:\/\/www\.inaturalist\.org\//.test(m.obs || '')) { const l = document.createElement('a'); l.href = m.obs; l.target = '_blank'; l.rel = 'noopener'; l.textContent = 'See the original photo'; kids.push(l); }
  const x = document.createElement('button'); x.className = 'pill'; x.textContent = 'Close'; x.onclick = () => { d.hidden = true; }; kids.push(x);
  d.replaceChildren(...kids); d.hidden = false;
}

// Small satellite map showing where you are standing and which way you face
function miniMap(pano) {
  const box = $('svmini'); box.hidden = false;
  if (!IM.mini) {
    IM.mini = new maplibregl.Map({container: box, interactive: false, attributionControl: false, center: [PLACE.lng, PLACE.lat], zoom: 16.4,
      style: {version: 8, sources: {sat: {type: 'raster', tileSize: 256, maxzoom: 19, tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}']}}, layers: [{id: 'sat', type: 'raster', source: 'sat'}]}});
    const dot = document.createElement('div'); dot.className = 'minidot'; IM.arrow = document.createElement('div'); IM.arrow.className = 'miniarrow'; dot.append(IM.arrow);
    IM.marker = new maplibregl.Marker({element: dot}).setLngLat([PLACE.lng, PLACE.lat]).addTo(IM.mini);
  }
  setTimeout(() => IM.mini.resize(), 50);
  pano.addListener('position_changed', () => { const p = pano.getPosition(); if (!p || !IM.mini) return; IM.marker.setLngLat([p.lng(), p.lat()]); IM.mini.easeTo({center: [p.lng(), p.lat()], duration: 400}); });
}
function closePlace() { IM.on = false; cancelAnimationFrame(IM.raf); IM.actors = []; IM.pano = null; $('svfx').replaceChildren(); $('svmini').hidden = true; $('svcard').hidden = true; $('sv').classList.remove('place'); }
$('b-place').onclick = openPlace;
