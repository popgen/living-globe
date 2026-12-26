// Immersive place: one continuous, walkable stretch of real 360° photos with wildlife cut out from real photos moving through it.
// Owner: Claude (visuals and wildlife). Uses loadGoogle, mapsKey, svMeters, svDist, svClose and SV from js/streetview.js,
// LivingPlaces from js/places.js and LivingEnvironment from js/environment.js.
// A place is data (assets/places/<id>/place.js). Nothing in this file names a particular place.
let PLACE = null;
const IM = {actors: [], raf: 0, pano: null, mini: null, on: false, spots: {}, where: new Map(), at: '', dots: []};
if (typeof window !== 'undefined') window.IM = IM;
const rnd = (a, b) => a + Math.random() * (b - a);
const GROUND = {stand: 1, bask: 1, near: 1};
const slugOf = m => m.slug || m.id.replace(/-\d+$/, '');
const camH = () => (PLACE && PLACE.camH) || 2.2;   // height of the camera that took the panoramas, metres
// Repeatable random numbers from a string, so the same panorama always shows the same animals in the same spots
function seeded(str) {
  let h = 1779033703 ^ str.length;
  for (let i = 0; i < str.length; i++) { h = Math.imul(h ^ str.charCodeAt(i), 3432918353); h = h << 13 | h >>> 19; }
  return () => { h = Math.imul(h ^ h >>> 16, 2246822507); h = Math.imul(h ^ h >>> 13, 3266489909); return ((h ^= h >>> 16) >>> 0) / 4294967296; };
}

async function openPlace(id) {
  let def;
  try { def = await LivingPlaces.load(id); } catch (e) { $('where').textContent = 'That place could not be opened just now.'; return; }
  const key = await mapsKey();
  if (!key) { realPhotos(def.lat, def.lng); return; }
  svClose(); PLACE = def; const run = SV.run, st = PLACE.start || {};
  $('sv').hidden = false; $('sv').classList.add('place'); $('svkey').hidden = true; $('svbar').hidden = true;
  $('svmsg').textContent = 'Opening ' + PLACE.name + '…'; $('svmsg').hidden = false; G.sv = [PLACE.lat, PLACE.lng];
  try {
    await loadGoogle(key);
    const svc = IM.svc = new google.maps.StreetViewService();
    let data = null;
    if (st.pano) try { data = (await svc.getPanorama({pano: st.pano})).data; } catch (e) {}   // ids can be retired; fall back to the coordinates
    if (!data) data = (await svc.getPanorama({location: {lat: st.lat ?? PLACE.lat, lng: st.lng ?? PLACE.lng}, radius: 300, preference: 'nearest', sources: ['google']})).data;
    if (run !== SV.run) return;
    const pano = new google.maps.StreetViewPanorama($('svpano'), {pano: data.location.pano, pov: {heading: st.heading ?? (data.links[0] || {heading: 0}).heading, pitch: st.pitch ?? 0}, zoom: 1,
      addressControl: false, fullscreenControl: false, showRoadLabels: false, zoomControl: false, panControl: false, motionTracking: false, clickToGo: true, linksControl: true});
    IM.pano = SV.pano = pano; IM.on = true; IM.at = ''; IM.where = new Map(); IM.station = null; IM.lastStation = undefined;
    $('svmsg').hidden = true;
    $('svwhere').textContent = PLACE.name + ' · ' + PLACE.sub + '. Real 360° photos by Google' + (data.imageDate ? ', taken ' + data.imageDate : '') + '. Follow the arrows on the path to walk.';
    $('svcount').textContent = 'Bringing in the wildlife…'; $('svbar').hidden = false;
    miniMap(pano); stationBar();
    const list = PLACE.cutouts || await (await fetch(PLACE.manifest)).json();
    if (run !== SV.run) return;
    await castActors(list, data.location.latLng.lat(), data.location.latLng.lng());
    if (run !== SV.run) return;
    const kinds = new Set(IM.actors.map(a => a.m.common)).size;
    $('svcount').textContent = PLACE.caption || (IM.actors.length + ' animals of ' + kinds + ' kinds, cut out from real photos taken here and placed where each kind has been recorded. Tap one.');
    pano.addListener('links_changed', () => arrive(run)); pano.addListener('pano_changed', () => arrive(run)); arrive(run);
    cancelAnimationFrame(IM.raf); IM.raf = requestAnimationFrame(tick);
    connectPlaceEnvironment(pano, run);
  } catch (e) { if (run === SV.run) { $('svmsg').textContent = 'Could not open ' + PLACE.name + ' just now. Check the connection and try again.'; $('svmsg').hidden = false; } }
}

function hideActor(a) {
  a.el.style.display = 'none';
  if (a.shadow) a.shadow.style.display = 'none';
}

function newActor(m, mode, len) {
  const el = document.createElement('img'); el.alt = m.common; el.draggable = false; el.className = 'fx'; el.style.display = 'none';
  const shadow = document.createElement('div'); shadow.className = 'fx-shadow'; shadow.style.display = 'none';
  const a = {m, el, shadow, mode, len, ph: Math.random() * 6.283, flip: Math.random() < .5 ? 1 : -1};
  el.onclick = e => { e.stopPropagation(); showActor(a); };
  el.onload = () => {
    if (a.blended) return;
    a.blended = true;
    try {
      const c = document.createElement('canvas'); c.width = el.naturalWidth || m.w; c.height = el.naturalHeight || m.h;
      const x = c.getContext('2d'); x.drawImage(el, 0, 0, c.width, c.height);
      const shaded = typeof blendCanvas === 'function' ? blendCanvas(c, [92, 108, 74]) : c;
      el.src = shaded.toDataURL('image/png');
    } catch (e) {}
  };
  el.src = PLACE.base + m.file;
  $('svfx').append(shadow); $('svfx').append(el); IM.actors.push(a); return a;
}

// Decide who appears and where.
// Flat places: ground animals stand at the exact coordinates of a recorded sighting.
// Steep places: a sighting's coordinates say nothing about which terrace or wall it was on, so ground animals are put on the
// path between this panorama and the next one (ground we know is there) or at spots set by hand at named viewpoints.
// Flyers and insects move relative to you in both.
async function castActors(list, lat, lng) {
  IM.actors = []; IM.spots = {}; $('svfx').replaceChildren();
  const bySlug = IM.bySlug = {}, slugByTaxon = {}; for (const m of list) { (bySlug[slugOf(m)] = bySlug[slugOf(m)] || []).push(m); slugByTaxon[m.taxon_id] = slugOf(m); }
  const steep = PLACE.terrain === 'steep', c = steep ? [PLACE.lat, PLACE.lng] : [lat, lng];
  try { const ids = Object.keys(slugByTaxon).join(',');
    const r = await fetch(`https://api.inaturalist.org/v1/observations?taxon_id=${ids}&lat=${c[0].toFixed(5)}&lng=${c[1].toFixed(5)}&radius=${PLACE.radiusKm || .9}&geo=true&acc_below=40&quality_grade=research&per_page=200&order_by=random`);
    if (r.ok) for (const o of (await r.json()).results || []) { const g = o.geojson && o.geojson.coordinates, t = o.taxon || {}; if (!g || o.obscured) continue;
      const id = (t.ancestor_ids || []).concat(t.id).reverse().find(x => slugByTaxon[x]); if (id) (IM.spots[slugByTaxon[id]] = IM.spots[slugByTaxon[id]] || []).push({lat: g[1], lng: g[0], uri: o.uri}); }
  } catch (e) {}
  for (const slug in PLACE.kinds) {
    const K = PLACE.kinds[slug], cuts = bySlug[slug] || [], opt = K[3] || {};
    if (!cuts.length || K[2] <= 0 || (opt.chance !== undefined && Math.random() > opt.chance)) continue;
    const free = (IM.spots[slug] || []).slice();
    // A kind that flies past uses only its in-flight cutouts; its perched ones are kept for viewpoints
    const use = K[1] === 'fly' && cuts.some(m => m.pose === 'flying') ? cuts.filter(m => m.pose === 'flying') : cuts;
    for (const m of use) {
      let mode = K[1]; const n = Math.max(1, Math.round(K[2] / use.length));
      if (m.pose === 'flying' && mode !== 'soar') mode = 'fly'; if (mode === 'soar' && m.pose !== 'flying') mode = 'stand';
      for (let i = 0; i < n; i++) {
        if (GROUND[mode] && !steep && !free.length) break;   // no evidence for a ground placement
        const a = newActor(m, mode, m.len || K[0]); a.slug = slug; a.opt = opt;
        if (GROUND[mode]) { if (steep) a.where = 'path'; else { const s = free.shift(); a.where = 'spot'; a.lat = s.lat; a.lng = s.lng; a.real = true; a.h = 0; } }
        else if (mode === 'soar') { a.h0 = Math.random() * 360; a.d = opt.far ? rnd(140, 220) : rnd(40, 70); a.len *= 1.5; }
        else if (mode === 'fly') { a.len *= 1.5; a.next = performance.now() / 1000 + rnd(2, 14) + i * (opt.gap ? opt.gap[0] : 9); }
        else { a.h0 = Math.random() * 360; a.d = rnd(1.8, 4.5); }   // dart, flutter: close to you
      }
    }
  }
  // Animals set by hand at named viewpoints: [heading, pitch, metres away] read off the panorama itself
  for (const s of PLACE.stations || []) for (const c of s.cast || []) {
    const cuts = (bySlug[c.kind] || []).filter(m => c.pose ? m.pose === c.pose : m.pose !== 'flying'), K = PLACE.kinds[c.kind]; if (!cuts.length || !K) continue;
    const R = seeded(PLACE.id + s.id + c.kind + c.at.join());
    for (let i = 0; i < (c.n || 1); i++) {
      const m = c.cut ? (cuts.find(x => x.id === c.cut) || cuts[0]) : cuts[Math.floor(R() * cuts.length)], a = newActor(m, 'stand', c.len || m.len || K[0]);
      a.slug = c.kind; a.opt = K[3] || {}; a.where = 'anchor'; a.st = s; a.c = c; a.u = c.to ? (i + .5 + (R() - .5) * .6) / (c.n || 1) : 0;
      a.flip = c.faces === 'left' ? -1 : c.faces === 'right' ? 1 : (R() < .5 ? 1 : -1);
    }
  }
}

// Where a panorama is and where it leads; asked once, then remembered
async function panoAt(id) {
  let p = IM.where.get(id);
  if (!p) { try { const d = (await IM.svc.getPanorama({pano: id})).data, q = d.location.latLng; p = {at: [q.lat(), q.lng()], links: (d.links || []).filter(l => l && l.pano)}; IM.where.set(id, p); } catch (e) { return null; } }
  return p;
}
const turn = (headingDeg, bearingRad) => { let t = headingDeg - bearingRad * 180 / Math.PI; while (t > 180) t -= 360; while (t < -180) t += 360; return t; };
// A point s metres along a leg, moved `side` metres to its right: [east, north] from the camera
function onLeg(leg, s, side) {
  const P = leg.pts; let i = 1, left = Math.max(0, s);
  for (; i < P.length; i++) { const L = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); if (left <= L || i === P.length - 1) { const u = Math.min(1, left / L), dx = (P[i][0] - P[i - 1][0]) / L, dy = (P[i][1] - P[i - 1][1]) / L;
    return [P[i - 1][0] + (P[i][0] - P[i - 1][0]) * u + dy * side, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * u - dx * side]; } left -= L; }
  return P[P.length - 1];
}

// Called on every new panorama: which viewpoint is this, and which animals are on the path here
async function arrive(run) {
  const pano = IM.pano; if (!pano || !IM.on || run !== SV.run) return;
  const id = pano.getPano(); if (!id || IM.at === id) return; IM.at = id;
  // Ask where this panorama is rather than trusting the viewer, which still reports the previous position for a moment after a jump
  const meta = await panoAt(id); if (run !== SV.run || IM.at !== id) return;
  const pos = pano.getPosition(), here = meta ? meta.at : pos ? [pos.lat(), pos.lng()] : null, links = meta ? meta.links.slice(0, 4) : [];
  IM.pid = id;
  // A viewpoint matches by panorama id. Only if no viewpoint has this id does standing within a metre and a half of one count,
  // which covers Google renumbering a panorama.
  const all = PLACE.stations || [];
  let st = all.find(s => s.pano === id) || null;
  if (!st && here) { st = all.find(s => s.lat && svMeters(here, [s.lat, s.lng])[0] < 1.5) || null; if (st) { st.pano = id; for (const l of st._layers || []) l.pano = id; } }
  IM.station = st;
  stationLabel();
  if (!here) return;
  const pool = IM.actors.filter(a => a.where === 'path'); for (const a of pool) a.live = false;
  // Where slopes and stairs make the ground ahead unknowable, path animals appear only at viewpoints marked as level ground
  if (!pool.length || (PLACE.pathAt === 'viewpoints' ? !(IM.station && IM.station.path) : (IM.station && IM.station.clearPath))) return;
  // The path away from here, as a line through the next panorama and the one after it: ground the camera really crossed
  const legs = [];
  for (const l of links.slice(0, 3)) {
    const one = await panoAt(l.pano); if (run !== SV.run || IM.at !== id) return; if (!one) continue;
    const [d1, b1] = svMeters(here, one.at); if (d1 < 1.5 || d1 > 30) continue;
    const pts = [[0, 0], [Math.sin(b1) * d1, Math.cos(b1) * d1]];
    // carry on through the link that bends least
    const on = one.links.filter(x => x.pano !== id).sort((x, y) => Math.abs(turn(x.heading, b1)) - Math.abs(turn(y.heading, b1)))[0];
    if (on && Math.abs(turn(on.heading, b1)) < 75) { const two = await panoAt(on.pano); if (run !== SV.run || IM.at !== id) return;
      if (two) { const [d2, b2] = svMeters(here, two.at); if (d2 > d1 + 1 && d2 < 40) pts.push([Math.sin(b2) * d2, Math.cos(b2) * d2]); } }
    let len = 0; for (let i = 1; i < pts.length; i++) len += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    legs.push({pts, len});
  }
  if (!legs.length) return;
  const R = seeded(PLACE.id + id), used = {};
  for (const a of pool) {
    const o = a.opt; let seen = used[a.slug];
    if (seen === undefined) seen = used[a.slug] = R() < (o.rate ?? .3) ? 0 : -1;   // does this kind show up at this panorama at all
    if (seen < 0 || seen >= (o.group || 1) || (seen > 0 && R() > .6)) continue;    // companions follow only some of the time
    used[a.slug] = seen + 1;
    const leg = legs[Math.floor(R() * legs.length)];
    // 4.5 m is about the nearest ground you can see without looking down; past 11 m the guess about its height gets poor
    a.live = true; a.leg = leg; a.along = Math.min(leg.len * .95, 4.5 + R() * Math.max(0, Math.min(11, leg.len) - 4.5)); a.side = (R() - .5) * 1.4; a.ph = R() * 6.283; a.flip = R() < .5 ? 1 : -1;
  }
}

// Angular waypoints with zero velocity at arrival, followed by a hover.
function trailFlight(a, t) {
  const p = a.ph, butterfly = a.mode === 'flutter';
  const clock = t / (butterfly ? 3.7 : 2.4) + p;
  const i = Math.floor(clock);
  const u = Math.min(1, (clock - i) / (butterfly ? .93 : .32));
  const ease = u*u*(3-2*u);
  function point(k, axis) {
    const v = Math.sin(k*12.9898 + axis*78.233 + p)*43758.5453;
    return v - Math.floor(v);
  }
  const blend = n => point(i,n)*(1-ease) + point(i+1,n)*ease;
  const drift = Math.sin(t*2.1+p);
  const beat = butterfly ? Math.sin(t*31 + p + 1.2*drift) : 0;
  return {
    heading: a.h0 + (blend(1)-.5)*26 + .4*drift,
    pitch: -19 + 15*blend(2) + (butterfly ? 1.2 : .15)*drift + .25*beat,
    distance: a.d*(.88 + .28*blend(3)),
    bank: (point(i+1,1)-point(i,1))*4*u*(1-u)*24 + 3*drift,
    tilt: butterfly ? 38 + 27*beat : 0
  };
}


// Small movements for an animal standing on the path: hops between resting spots, a peck or a look around in between
function pathMove(a, t) {
  const mv = a.opt.move; if (!mv) return {along: 0, side: 0, lift: 0, rot: 0, face: 0};
  if (mv.glide) return {along: 0, side: mv.glide * Math.sin(t * .09 + a.ph), lift: 0, rot: 3 * Math.sin(t * 1.7 + a.ph), face: Math.cos(t * .09 + a.ph) > 0 ? 1 : -1};
  const clock = t / mv.every + a.ph, k = Math.floor(clock), u = Math.min(1, (clock - k) / (mv.air / mv.every)), e = u * u * (3 - 2 * u);
  const at = (i, axis) => { const v = Math.sin(i * 12.9898 + axis * 78.233 + a.ph) * 43758.5453; return (v - Math.floor(v) - .5) * 2 * mv.reach; };
  const s0 = at(k - 1, 1), s1 = at(k, 1), l0 = at(k - 1, 2) * .6, l1 = at(k, 2) * .6, face = s1 >= s0 ? 1 : -1;
  const peck = u >= 1 && mv.peck ? face * mv.peck * Math.pow(Math.max(0, Math.sin(t * 2.6 + a.ph * 3)), 10) : 0;
  return {along: l0 + (l1 - l0) * e, side: s0 + (s1 - s0) * e, lift: u < 1 ? mv.lift * Math.sin(Math.PI * u) : 0, rot: peck, face};
}

function project(hd, pt, Hh, Pp, f, W, H) {
  const x = Math.sin(hd) * Math.cos(pt), y = Math.sin(pt), z = Math.cos(hd) * Math.cos(pt);
  const xr = x * Math.cos(Hh) - z * Math.sin(Hh), zr = x * Math.sin(Hh) + z * Math.cos(Hh), yc = y * Math.cos(Pp) - zr * Math.sin(Pp), zc = y * Math.sin(Pp) + zr * Math.cos(Pp);
  return {X: W / 2 + f * xr / zc, Y: H / 2 - f * yc / zc, zc};
}

function tick(now) {
  if (!IM.on || !IM.pano) return; IM.raf = requestAnimationFrame(tick);
  const pano = IM.pano, pos = pano.getPosition(); if (!pos) return;
  const pov = pano.getPov(), zoom = pano.getZoom() || 1, box = $('svfx'), W = box.clientWidth, H = box.clientHeight;
  const f = (W / 2) / Math.tan(90 / Math.pow(2, zoom) * Math.PI / 180), t = now / 1000, rad = Math.PI / 180, CAM_H = camH();
  const Hh = pov.heading * rad, Pp = pov.pitch * rad, here = [pos.lat(), pos.lng()];
  const occupied = [];
  for (const l of IM.layers || []) if (l.drift) l.heading = l.h0 + l.drift * Math.sin(t * (l.rate || .03) + (l.phase || 0));   // mist slides sideways
  for (const a of IM.actors) {
    let hd, pt, d, tilt = 0, rot = 0, sx = 1, sy = 1, anchor = 1, face = a.flip;
    if (a.where === 'spot') { const r = svMeters(here, [a.lat, a.lng]); d = Math.max(r[0], 4); hd = r[1]; pt = Math.atan2(a.h - CAM_H, d);
      sy = 1 + .012 * Math.sin(t * 1.3 + a.ph); if (a.mode === 'stand') rot = 1.2 * Math.sin(t * .6 + a.ph); }
    else if (a.where === 'path') {
      if (!a.live) { hideActor(a); continue; }
      const mv = pathMove(a, t), [x, y] = onLeg(a.leg, a.along + mv.along, a.side + mv.side);
      d = Math.hypot(x, y); hd = Math.atan2(x, y); pt = Math.atan2(mv.lift - CAM_H, d); rot = mv.rot; face = mv.face || a.flip; sy = 1 + .012 * Math.sin(t * 1.3 + a.ph); }
    else if (a.where === 'anchor') {
      if (a.st.debug ? a.st.pano !== IM.pid : a.st !== IM.station) { hideActor(a); continue; }
      const A = a.c.at, B = a.c.to || A, u = a.u;
      hd = (A[0] + (B[0] - A[0]) * u) * rad; pt = (A[1] + (B[1] - A[1]) * u) * rad; d = A[2] + (B[2] - A[2]) * u;
      sy = 1 + .012 * Math.sin(t * 1.3 + a.ph); if (a.c.act === 'perch') rot = 2.5 * Math.sin(t * .9 + a.ph) + 9 * Math.pow(Math.max(0, Math.sin(t * .7 + a.ph * 2)), 14); }
    else if (a.mode === 'soar') { d = a.d; hd = (a.h0 + 28 * Math.sin(t * .06 + a.ph) + t * .4) * rad; pt = ((a.opt.pitch || 34) + 9 * Math.sin(t * .045 + a.ph)) * rad; rot = 14 * Math.sin(t * .08 + a.ph); anchor = .5; face = Math.cos(t * .06 + a.ph) > 0 ? 1 : -1; }
    else if (a.mode === 'fly') {
      const o = a.opt, P = o.p || [15, 29], D = o.d || [28, 60], V = o.rate || [9, 15], G = o.gap || [8, 30], sw = o.swoop || 1.5;
      if (a.t0 === undefined) { if (t < a.next) { hideActor(a); continue; } a.dir = Math.random() < .5 ? 1 : -1; a.hs = pov.heading - a.dir * rnd(75, 100); a.t0 = t; a.p0 = rnd(P[0], P[1]); a.d = rnd(D[0], D[1]); a.rate = rnd(V[0], V[1]); }
      const el = t - a.t0, off = a.dir * a.rate * el; if (Math.abs(off) > 200) { a.t0 = undefined; a.next = t + rnd(G[0], G[1]); hideActor(a); continue; }
      d = a.d; hd = (a.hs + off) * rad; pt = (a.p0 + sw * Math.sin(el * .9 + a.ph)) * rad; rot = -a.dir * (3 + sw) * Math.cos(el * .9 + a.ph); anchor = .5; face = a.dir; }
    else {
      const path = trailFlight(a,t);
      d = path.distance; anchor = .5;
      hd = path.heading * rad; pt = path.pitch * rad;
      rot = path.bank; tilt = path.tilt;
    }
    const v = project(hd, pt, Hh, Pp, f, W, H), zc = v.zc;
    const px = f * a.len / d * (a.len < .12 ? 1.6 : 1);
    if (zc <= .05 || px < 7 || (a.where === 'spot' && d > 190)) { hideActor(a); continue; }
    const X = v.X, Y = v.Y, sc = px / Math.max(a.m.w, a.m.h), w = a.m.w * sc, h = a.m.h * sc;
    if (X < -w || X > W + w || Y < -h || Y > H + h) { hideActor(a); continue; }
    // Suppress stacked observations and implausibly large foreground cutouts.
    if (a.where === 'spot') {
      if (px > .38*H || occupied.some(b => Math.abs(b.x-X)<(b.w+w)*.48 && Math.abs(b.y-Y+h/2)<(b.h+h)*.48)) {
        hideActor(a); continue;
      }
      occupied.push({x:X,y:Y-h/2,w,h});
    }
    // Approximate fixed world-space key light and distance haze.
    const haze = Math.min(.32, d/260);
    const ground = typeof samplePanoGround === 'function' ? samplePanoGround(X, Y) : null;
    const groundLum = ground ? (ground[0] + ground[1] + ground[2]) / 3 : 120;
    const light = (.90 + .07*Math.cos(hd-.8) + .05*Math.sin(pt) - tilt*.001) * Math.max(.88, Math.min(1.06, .82 + groundLum / 380));
    const contact = anchor === 1 ? ' drop-shadow(0 3px 2px rgba(24,18,8,.34))' : '';
    const filter = 'brightness('+light.toFixed(2)+') saturate('+(.96-haze).toFixed(2)+') contrast('+(1-haze).toFixed(2)+')'+contact;
    if (filter !== a.filter) { a.el.style.filter = filter; a.filter = filter; }
    if (a.shadow) {
      if (anchor === 1) {
        a.shadow.style.display = '';
        a.shadow.style.width = (w * .72) + 'px'; a.shadow.style.height = Math.max(6, h * .16) + 'px';
        a.shadow.style.transform = `translate(${X - w * .36}px,${Y - h * .08}px)`;
        a.shadow.style.opacity = String(Math.max(.18, .42 - haze));
      } else a.shadow.style.display = 'none';
    }
    a.el.style.transformOrigin = anchor === 1 ? '50% 100%' : '50% 50%';
    const want = a.m.faces === 'front' ? 1 : (a.m.faces === 'left' ? -1 : 1) * face;   // flip so the animal faces the way it moves
    a.el.style.display = ''; a.el.style.width = w + 'px'; a.el.style.height = h + 'px'; a.el.style.zIndex = Math.round(100000 / d);
    a.el.style.transform = `translate(${X - w / 2}px,${Y - h * anchor}px) rotate(${rot}deg) rotateY(${tilt}deg) scale(${sx * want},${sy})`;
  }
  if (IM.mini && IM.arrow) IM.arrow.style.transform = `rotate(${pov.heading}deg)`;
  if (IM.grid) drawGrid(W, H, f, Hh, Pp);
}

const trailTaxa = new Map();
function trailInfo(m) {
  const box = document.createElement('div');
  const photo = document.createElement('img');
  photo.alt = m.common;
  photo.style.cssText = 'width:100%;height:145px;object-fit:contain';
  photo.onerror = () => { photo.onerror = null; photo.src = PLACE.base + m.file; };
  photo.src = m.photo_id ? 'https://inaturalist-open-data.s3.amazonaws.com/photos/' + m.photo_id + '/medium.' + (m.ext || 'jpg') : PLACE.base + m.file;
  const note = document.createElement('p');
  note.textContent = (PLACE.notes || {})[slugOf(m)] || m.common;
  const extra = document.createElement('div');
  const link = document.createElement('a');
  link.href = 'https://www.inaturalist.org/taxa/' + m.taxon_id;
  link.target = '_blank'; link.rel = 'noopener';
  link.textContent = 'Range map and more photos on iNaturalist';
  box.append(photo,note,extra,link);
  const id = m.taxon_id;
  if (!trailTaxa.has(id)) {
    trailTaxa.set(id, fetch('https://api.inaturalist.org/v1/taxa/' + id + '?locale=en')
      .then(r => { if (!r.ok) throw Error(); return r.json(); })
      .then(data => data.results[0])
      .catch(() => { trailTaxa.delete(id); }));
  }
  trailTaxa.get(id).then(t => {
    if (!t) return;
    const family = (t.ancestors || []).find(x => x.rank === 'family');
    if (family) extra.textContent = 'Family · ' + family.name;
    if (Number.isFinite(t.observations_count)) {
      const count = document.createElement('p');
      count.textContent = t.observations_count.toLocaleString() + ' observations worldwide on iNaturalist';
      extra.append(count);
    }
  });
  return box;
}


function showActor(a) {
  const m = a.m, d = $('svcard'), p = IM.pano.getPosition(), here = [p.lat(), p.lng()];
  const near = (IM.spots[a.slug || slugOf(m)] || []).reduce((best, s) => Math.min(best, svMeters(here, [s.lat, s.lng])[0]), Infinity);
  const seen = isFinite(near) ? ' The nearest recorded sighting is ' + (near < 15 ? 'a few metres' : svDist(near)) + ' from where you are standing.' : '';
  const how = a.where === 'spot' ? 'Placed where one was recorded, ' + svDist(svMeters(here, [a.lat, a.lng])[0]) + ' from you.'
    : a.where === 'path' ? 'Placed on the path in front of you; the exact spot is ours.' + seen
    : a.where === 'anchor' ? 'Placed by hand at this viewpoint.' + seen
    : 'Recorded here. Its movement is animated, not filmed.';
  const h = document.createElement('h2'); h.textContent = m.common;
  const s = document.createElement('div'); s.className = 's'; s.textContent = m.sci + (m.local ? ' · ' + m.local : '');
  const k = document.createElement('div'); k.textContent = how;
  const c = document.createElement('div'); c.className = 'credit'; c.textContent = 'Cut out from a real photo' + (m.taken ? ' taken ' + m.taken : '') + ': ' + m.attribution;
  d.style.maxHeight = 'calc(100% - 80px)';
  d.style.overflowY = 'auto';
  k.className = 'credit';
  const kids = [h, s, trailInfo(m), k, c];
  if (/^https:\/\/www\.inaturalist\.org\//.test(m.obs || '')) { const l = document.createElement('a'); l.href = m.obs; l.target = '_blank'; l.rel = 'noopener'; l.textContent = 'See the original photo'; kids.push(l); }
  const x = document.createElement('button'); x.className = 'pill'; x.textContent = 'Close'; x.onclick = () => { d.hidden = true; }; kids.unshift(x);
  d.replaceChildren(...kids); d.hidden = false; d.scrollTop = 0;
}

// Small satellite map showing where you are standing, which way you face and where the named viewpoints are
function miniMap(pano) {
  const box = $('svmini'), c = [PLACE.lng, PLACE.lat], z = PLACE.miniZoom || 16.4; box.hidden = false;
  // Built afresh for each place: satellite tiles stop at different zooms in different parts of the world
  if (IM.mini) { IM.mini.remove(); IM.mini = null; }
  IM.mini = new maplibregl.Map({container: box, interactive: false, attributionControl: false, center: c, zoom: z,
    style: {version: 8, sources: {sat: {type: 'raster', tileSize: 256, maxzoom: PLACE.miniMaxZoom || 19, tiles: ['https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}']}}, layers: [{id: 'sat', type: 'raster', source: 'sat'}]}});
  const dot = document.createElement('div'); dot.className = 'minidot'; IM.arrow = document.createElement('div'); IM.arrow.className = 'miniarrow'; dot.append(IM.arrow);
  IM.marker = new maplibregl.Marker({element: dot}).setLngLat(c).addTo(IM.mini);
  IM.dots = [];
  for (const s of PLACE.stations || []) if (s.lat) { const e = document.createElement('div'); e.className = 'ministation'; e.title = s.name; IM.dots.push(new maplibregl.Marker({element: e}).setLngLat([s.lng, s.lat]).addTo(IM.mini)); }
  setTimeout(() => IM.mini.resize(), 50);
  pano.addListener('position_changed', () => { const p = pano.getPosition(); if (!p || !IM.mini || IM.pano !== pano) return; IM.marker.setLngLat([p.lng(), p.lat()]); IM.mini.easeTo({center: [p.lng(), p.lat()], duration: 400}); });
}

// Named viewpoints: buttons that take you straight to a spot where animals were placed by hand
function stationBar() {
  const row = $('svstations'), list = PLACE.stations || []; row.replaceChildren(); row.hidden = !list.length; if (!list.length) return;
  const mk = (text, f, label) => { const b = document.createElement('button'); b.className = 'pill'; b.textContent = text; if (label) b.setAttribute('aria-label', label); b.onclick = f; return b; };
  // Next and previous go round the viewpoints in order, carrying on from the last one visited
  const step = d => { const i = IM.station ? list.indexOf(IM.station) : (IM.lastStation ?? (d > 0 ? -1 : 0)); goStation(list[(i + d + list.length) % list.length]); };
  const name = document.createElement('span'); name.id = 'svstname';
  row.append(mk('‹', () => step(-1), 'Previous viewpoint'), name, mk('Next viewpoint ›', () => step(1)));
  stationLabel();
}
function stationLabel() {
  const el = $('svstname'), list = (PLACE && PLACE.stations) || []; if (!el) return;
  const i = list.indexOf(IM.station); if (i >= 0) IM.lastStation = i;
  el.textContent = i < 0 ? list.length + ' viewpoints where animals were placed by hand' : (i + 1) + ' of ' + list.length + ' · ' + IM.station.name;
}
async function goStation(s) {
  const pano = IM.pano, run = SV.run; if (!pano || !IM.svc) return;
  let id = s.pano;
  if (id) try { await IM.svc.getPanorama({pano: id}); } catch (e) { id = ''; }
  if (!id && s.lat) try { id = (await IM.svc.getPanorama({location: {lat: s.lat, lng: s.lng}, radius: 25, preference: 'nearest', sources: ['google']})).data.location.pano; } catch (e) {}
  if (!id || run !== SV.run || IM.pano !== pano) return;
  pano.setPano(id); if (s.pov) pano.setPov({heading: s.pov[0], pitch: s.pov[1]}); $('svcard').hidden = true;
}

function closePlace() { if (IM.stopEnvironment) { IM.stopEnvironment(); IM.stopEnvironment = null; }  IM.on = false; cancelAnimationFrame(IM.raf); IM.actors = []; IM.layers = []; IM.pano = null; IM.station = null; IM.at = ''; $('svfx').replaceChildren(); $('svmini').hidden = true; $('svcard').hidden = true; $('svstations').hidden = true; $('sv').classList.remove('place'); }

// One button per place, from assets/places/index.js
if (typeof LivingPlaces !== 'undefined' && $('bplaces') && $('bplaces').append) for (const p of LivingPlaces.index) { const b = document.createElement('button'); b.className = 'pill feature'; b.textContent = p.label || ('Walk ' + p.name); b.onclick = () => openPlace(p.id); $('bplaces').append(b); }
// A glowing dot on the globe for each place; pressing it steps in
if (typeof maplibregl !== 'undefined' && typeof map !== 'undefined' && typeof LivingPlaces !== 'undefined') for (const p of LivingPlaces.index) {
  const e = document.createElement('button'); e.className = 'placedot'; e.title = p.label || p.name; e.setAttribute('aria-label', p.label || p.name);
  e.onclick = ev => { ev.stopPropagation(); openPlace(p.id); };
  new maplibregl.Marker({element: e}).setLngLat([p.lng, p.lat]).addTo(map);
}
// For tests and tools that load this file on its own
function usePlace(def) { PLACE = def; }

async function connectPlaceEnvironment(pano, run) {
  try {
    let shared = [];
    try { const response = await fetch('assets/environment/manifest.json'); if (response.ok) { const manifest = await response.json(); if (Array.isArray(manifest.layers)) shared = manifest.layers; } } catch (e) {}
    if (run !== SV.run || !IM.on || IM.pano !== pano) return;
    // Layers a place calibrated for its own viewpoints ride on the same engine, tied to that viewpoint's panorama
    const own = [];
    for (const s of PLACE.stations || []) { s._layers = (s.layers || []).map(l => Object.assign({}, l, {pano: s.pano || 'unresolved:' + s.id, src: PLACE.base + l.src, h0: l.heading})); own.push(...s._layers); }
    IM.layers = own;
    if (IM.stopEnvironment) IM.stopEnvironment();
    const box = $('svfx');
    IM.stopEnvironment = LivingEnvironment.mount(box, () => {
      if (!IM.on || IM.pano !== pano) return null;
      const pov = pano.getPov();
      return {heading:pov.heading,pitch:pov.pitch,pano:pano.getPano(),
        width:box.clientWidth,height:box.clientHeight,fov:180/Math.pow(2,pano.getZoom() || 1)};
    }, shared.concat(own).filter(layer => typeof layer.pano === 'string' && layer.pano.length > 0));
  } catch (error) { console.warn('Optional environment unavailable', error); }
}

// Setting-up aid, switched on by adding ?grid to the address: a labelled heading,pitch grid over the panorama for reading
// off where to put things, and placeDebug.put('kind', heading, pitch, metres) to try a placement before writing it into a place file.
IM.grid = typeof location !== 'undefined' && /[?&]grid\b/.test(location.search);
function drawGrid(W, H, f, Hh, Pp) {
  let cv = $('svgrid'); if (!cv) { cv = document.createElement('canvas'); cv.id = 'svgrid'; cv.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:999999'; $('svfx').append(cv); }
  if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  const g = cv.getContext('2d'), h0 = Math.round(Hh * 18 / Math.PI) * 10; g.clearRect(0, 0, W, H); g.font = '11px monospace'; g.textAlign = 'center'; g.lineWidth = 3; g.strokeStyle = '#000b';
  for (let dh = -70; dh <= 70; dh += 5) for (let p = -45; p <= 45; p += 5) {
    const v = project((h0 + dh) * Math.PI / 180, p * Math.PI / 180, Hh, Pp, f, W, H); if (v.zc <= .05 || v.X < 0 || v.X > W || v.Y < 0 || v.Y > H) continue;
    g.fillStyle = p === 0 ? '#ff0' : '#0ff'; g.fillRect(v.X - 1, v.Y - 1, 3, 3);
    if (dh % 10 === 0 && p % 10 === 0) { const s = (((h0 + dh) % 360) + 360) % 360 + ',' + p; g.strokeText(s, v.X, v.Y - 4); g.fillText(s, v.X, v.Y - 4); }
  }
}
const placeDebug = {
  put(kind, heading, pitch, metres, o = {}) {
    const cuts = (IM.bySlug || {})[kind] || [], K = PLACE.kinds[kind] || []; if (!cuts.length) return 'no cutout for ' + kind;
    const a = newActor(cuts.find(x => x.id === o.cut) || cuts[0], 'stand', o.len || K[0] || .3);
    a.slug = kind; a.opt = {}; a.where = 'anchor'; a.dbg = true; a.st = {debug: true, pano: IM.pid}; a.c = {kind, at: [heading, pitch, metres], act: o.act}; a.u = 0; a.flip = o.faces === 'left' ? -1 : 1;
    return IM.actors.filter(x => x.dbg).length;
  },
  clear() { IM.actors = IM.actors.filter(a => { if (a.dbg) a.el.remove(); return !a.dbg; }); },
  here() { const p = IM.pano.getPosition(), v = IM.pano.getPov(); return {pano: IM.pid, lat: +p.lat().toFixed(6), lng: +p.lng().toFixed(6), heading: Math.round(v.heading), pitch: Math.round(v.pitch), links: (IM.pano.getLinks() || []).map(l => Math.round(l.heading))}; }
};
if (typeof window !== 'undefined') window.placeDebug = placeDebug;
