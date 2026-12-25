// Real 360° photos via Google Street View, with locally photographed wildlife pinned into the view.
// Owner: ChatGPT (globe data and infrastructure). Wildlife pins and photo-first ground entry added by Claude at Lucas's request.
const SV = {pano: null, pins: [], info: null, run: 0};
function loadGoogle(key) { return new Promise((res, rej) => { if (window.google && google.maps && google.maps.StreetViewService) return res();
  window.__gm = () => res(); window.gm_authFailure = () => { try { localStorage.removeItem('gkey'); } catch (e) {} $('svmsg').textContent = 'Google rejected the map key. Check that the Maps JavaScript API is enabled for it and that this site is on its allowed websites list.'; $('svmsg').hidden = false; };
  const s = document.createElement('script'); s.src = 'https://maps.googleapis.com/maps/api/js?key=' + encodeURIComponent(key) + '&callback=__gm&v=weekly'; s.onerror = () => rej(new Error('load')); document.head.append(s); }); }
async function mapsKey() {
  if (SV.key) return SV.key;
  let key = ''; try { key = localStorage.getItem('gkey') || ''; } catch (e) {}
  if (!key) { try { const r = await fetch('/api/config'); if (r.ok) key = String((await r.json()).googleMapsKey || ''); } catch (e) {} }
  return (SV.key = key);
}
const svMeters = (a, b) => { const dx = (b[1] - a[1]) * 111320 * Math.cos(a[0] * Math.PI / 180), dy = (b[0] - a[0]) * 110570; return [Math.hypot(dx, dy), Math.atan2(dx, dy)]; };
const svDist = m => m < 950 ? Math.round(m / 10) * 10 + ' m' : (m / 1000).toFixed(1) + ' km';

// Opens the nearest real panorama. Resolves true if one was shown. maxMeters limits how far away it may be.
async function realPhotos(lat, lng, maxMeters) {
  const key = await mapsKey(), run = ++SV.run;
  $('sv').hidden = false; $('svmsg').hidden = true; $('svkey').hidden = !!key; $('svbar').hidden = true; $('svalts').replaceChildren(); G.sv = [lat, lng];
  if (!key) return false;
  $('svmsg').textContent = 'Looking for real 360° photos near this spot…'; $('svmsg').hidden = false;
  try { await loadGoogle(key);
    const svc = new google.maps.StreetViewService();
    const {data} = await svc.getPanorama({location: {lat, lng}, radius: maxMeters || 5000, preference: 'nearest', sources: ['outdoor']});
    if (run !== SV.run) return false;
    SV.pano = new google.maps.StreetViewPanorama($('svpano'), {pano: data.location.pano, pov: {heading: 0, pitch: 0}, addressControl: false, fullscreenControl: false, motionTracking: false});
    SV.pano.addListener('pano_changed', () => { clearTimeout(SV.t); SV.t = setTimeout(svWildlife, 700); });
    $('svmsg').hidden = true; svCaption(data); svAlternatives(svc, lat, lng, run); $('svcount').textContent = ''; SV.t = setTimeout(svWildlife, 1500);
    return true;
  } catch (e) {
    if (run === SV.run) $('svmsg').textContent = 'No real 360° photos were found within ' + svDist(maxMeters || 5000) + ' of this spot.';
    return false;
  }
}
function svCaption(data) {
  const p = data.location.latLng, [d] = svMeters(G.sv, [p.lat(), p.lng()]);
  $('svwhere').textContent = 'Real photo' + (data.imageDate ? ', taken ' + data.imageDate : '') + ' · ' + (d < 30 ? 'at the spot you chose' : svDist(d) + ' from the spot you chose') + (data.location.description ? ' · ' + data.location.description : '');
  $('svbar').hidden = false;
}
// Other real panoramas around the chosen spot, so you can hop between viewpoints
async function svAlternatives(svc, lat, lng, run) {
  const seen = new Map(), jobs = [];
  for (const r of [700, 2200]) for (let k = 0; k < 8; k++) { const b = k * Math.PI / 4, loc = {lat: lat + r * Math.cos(b) / 110570, lng: lng + r * Math.sin(b) / (111320 * Math.cos(lat * Math.PI / 180))};
    jobs.push(svc.getPanorama({location: loc, radius: 600, preference: 'nearest', sources: ['outdoor']}).then(({data}) => { if (!seen.has(data.location.pano)) seen.set(data.location.pano, data); }).catch(() => {})); }
  await Promise.all(jobs); if (run !== SV.run || !SV.pano) return;
  const cur = SV.pano.getPano(), list = [...seen.values()].filter(d => d.location.pano !== cur)
    .map(d => ({d, m: svMeters([lat, lng], [d.location.latLng.lat(), d.location.latLng.lng()])[0]})).sort((a, b) => a.m - b.m).slice(0, 6);
  for (const {d, m} of list) { const b = document.createElement('button'); b.className = 'pill'; b.textContent = svDist(m) + ' away' + (d.location.description ? ' · ' + String(d.location.description).slice(0, 28) : '');
    b.onclick = () => { SV.pano.setPano(d.location.pano); svCaption(d); }; $('svalts').append(b); }
}
// Pin wildlife photographed around the panorama into the view, in the direction it was really seen
async function svWildlife() {
  if (!SV.pano || $('sv').hidden) return;
  const pos = SV.pano.getPosition(); if (!pos) return;
  const here = [pos.lat(), pos.lng()], id = SV.pano.getPano(), wr = SV.wrun = (SV.wrun || 0) + 1;
  let res = [];
  try { const r = await fetch(`https://api.inaturalist.org/v1/observations?lat=${here[0].toFixed(5)}&lng=${here[1].toFixed(5)}&radius=1.5&photos=true&geo=true&quality_grade=research&per_page=200&order_by=votes&locale=en`);
    if (r.ok) res = (await r.json()).results || []; } catch (e) {}
  if (!SV.pano || SV.pano.getPano() !== id || wr !== SV.wrun) return;
  for (const m of SV.pins) m.setMap(null); SV.pins = [];
  const cand = [];
  for (const o of res) { const g = o.geojson && o.geojson.coordinates, ph = o.photos && o.photos[0]; if (!g || o.obscured || !ph || !/^https:\/\//.test(ph.url || '')) continue;
    const [d, b] = svMeters(here, [g[1], g[0]]); cand.push({o, d, b, url: ph.url}); }
  cand.sort((a, b) => a.d - b.d); const per = {}; let n = 0;
  for (const c of cand) { const t = c.o.taxon || {}; per[t.id] = (per[t.id] || 0) + 1; if (per[t.id] > 2 || n >= 45) continue; n++;
    const show = c.d <= 40 ? Math.max(8, c.d) : 22 + Math.min(18, c.d / 80);   // far sightings are drawn nearer, in their true direction
    const p = {lat: here[0] + show * Math.cos(c.b) / 110570, lng: here[1] + show * Math.sin(c.b) / (111320 * Math.cos(here[0] * Math.PI / 180))};
    const mk = new google.maps.Marker({position: p, map: SV.pano, title: t.preferred_common_name || t.name || '', icon: {url: c.url, scaledSize: new google.maps.Size(54, 54)}});
    mk.addListener('click', () => {
      const box = document.createElement('div'); box.style.cssText = 'color:#111;font:13px/1.4 system-ui,sans-serif;max-width:230px';
      const im = document.createElement('img'); im.src = c.url.replace('/square.', '/medium.'); im.alt = ''; im.style.cssText = 'width:100%;border-radius:6px;display:block;margin-bottom:6px';
      const h = document.createElement('b'); h.textContent = t.preferred_common_name || t.name || 'Unnamed';
      const s = document.createElement('div'); s.style.fontStyle = 'italic'; s.textContent = t.name || '';
      const k = document.createElement('div'); k.textContent = 'Photographed ' + svDist(c.d) + ' from this viewpoint' + (c.o.observed_on ? ' on ' + c.o.observed_on : '') + (c.o.user && c.o.user.login ? ' by ' + c.o.user.login : '');
      box.append(im, h, s, k);
      if (/^https:\/\/www\.inaturalist\.org\//.test(c.o.uri || '')) { const a = document.createElement('a'); a.href = c.o.uri; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'See the sighting'; box.append(a); }
      if (SV.info) SV.info.close(); SV.info = new google.maps.InfoWindow({content: box}); SV.info.open(SV.pano, mk);
    });
    SV.pins.push(mk); }
  $('svcount').textContent = n ? n + ' real wildlife sightings pinned around you. Tap one.' : 'No wildlife sightings recorded within 1.5 km of this viewpoint.';
}
function svClose() { SV.run++; for (const m of SV.pins) m.setMap(null); SV.pins = []; SV.pano = null; $('sv').hidden = true; $('svpano').replaceChildren(); }
// Ground entry: real photos first, the drawn 3D model only where no real panorama is close by
async function standAt(lat, lng) {
  if (await mapsKey()) { if (await realPhotos(lat, lng, 1500)) return; svClose(); }
  enterGround(lat, lng);
}
$('g360').onclick = () => realPhotos(G.lat, G.lng);
$('b-360').onclick = () => { if (map.getZoom() < 10) { $('where').textContent = 'Zoom in closer first, then press Real 360° photos'; return; } const c = map.getCenter(); realPhotos(c.lat, c.lng); };
$('b-stand').onclick = () => { if (map.getZoom() < 10) { $('where').textContent = 'Zoom in closer first, then press Stand here'; return; } const c = map.getCenter(); standAt(c.lat, c.lng); };
$('svexit').onclick = svClose;
$('sv3d').onclick = () => { const [a, b] = G.sv; svClose(); enterGround(a, b); };
$('svkey').onsubmit = e => { e.preventDefault(); const k = $('svinput').value.trim(); if (!k) return; try { localStorage.setItem('gkey', k); } catch (err) {} SV.key = ''; $('svinput').value = ''; realPhotos(G.sv[0], G.sv[1]); };
