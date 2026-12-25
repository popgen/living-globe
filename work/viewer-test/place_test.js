const {chromium} = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = '/home/claude/globe', which = process.argv[2] || 'machu-picchu';
const types = {'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png'};
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/api/config') { r.writeHead(200, {'content-type': 'application/json'}); return r.end('{"googleMapsKey":"test"}'); }
  const f = path.join(ROOT, u === '/' ? 'index.html' : u); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end('nf'); } r.writeHead(200, {'content-type': types[path.extname(f)] || 'application/octet-stream'}); r.end(b); }); });
(async () => {
  await new Promise(r => srv.listen(8765, r));
  const b = await chromium.launch(), pg = await b.newPage({viewport: {width: 1280, height: 720}});
  const errs = []; pg.on('pageerror', e => errs.push('PAGEERROR ' + e.message)); pg.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|tile|net::/.test(m.text())) errs.push('CONSOLE ' + m.text().slice(0, 200)); });
  const C = which === 'machu-picchu' ? [-13.16331, -72.54555] : [25.3823, -80.6094];
  await pg.route('https://api.inaturalist.org/**', route => { const u = route.request().url();
    if (u.includes('/observations?taxon_id=')) { const ids = decodeURIComponent(u.match(/taxon_id=([^&]+)/)[1]).split(','); const results = [];
      ids.forEach((id, i) => { for (let k = 0; k < 4; k++) results.push({uri: 'https://www.inaturalist.org/observations/' + (1000 + i * 10 + k), geojson: {coordinates: [C[1] + (k - 1.5) * 0.00012 + i * 0.00002, C[0] + (i % 5 - 2) * 0.0001]}, taxon: {id: +id, ancestor_ids: []}}); });
      return route.fulfill({contentType: 'application/json', headers: {'access-control-allow-origin': '*'}, body: JSON.stringify({results})}); }
    return route.fulfill({contentType: 'application/json', headers: {'access-control-allow-origin': '*'}, body: '{"results":[],"total_results":0}'}); });
  await pg.addInitScript(([C]) => {
    const m = 1 / 110570, P = {}; const mk = (id, dn, de, links) => P[id] = {id, lat: C[0] + dn * m, lng: C[1] + de * m / Math.cos(C[0] * Math.PI / 180), links: links.map(([p, h]) => ({pano: p, heading: h, description: ''}))};
    mk('ZJFJVfpqqVgC7yLdCiN32g', 0, 0, [['P1', 0], ['P2', 180]]); mk('P0', 0, 0, [['P1', 0], ['P2', 180]]); mk('P1', 5, 0, [['P0', 180], ['P3', 20]]); mk('P2', -4, 1, [['P0', 0]]); mk('P3', 10, 2, [['P1', 200]]);
    window.__P = P;
    window.google = {maps: {
      StreetViewService: class { async getPanorama(q) { const X = P[q.pano] || P.P0; if (q.pano && !P[q.pano]) throw new Error('ZERO_RESULTS'); return {data: {location: {pano: X.id, latLng: {lat: () => X.lat, lng: () => X.lng}}, links: X.links, imageDate: '2015-08'}}; } },
      StreetViewPanorama: class { constructor(el, o) { this.id = o.pano; this.pov = o.pov; this.ls = {}; el.style.background = 'linear-gradient(#9bc 0%,#cde 48%,#7a6 52%,#554 100%)'; window.__pano = this; }
        getPano() { return this.id; } getPosition() { const X = P[this.id]; return {lat: () => X.lat, lng: () => X.lng}; } getPov() { return this.pov; } getZoom() { return 1; } getLinks() { return P[this.id].links; }
        setPano(id) { this.id = id; for (const n of ['pano_changed', 'position_changed', 'links_changed']) (this.ls[n] || []).forEach(f => f()); } setPov(p) { this.pov = p; }
        addListener(n, f) { (this.ls[n] = this.ls[n] || []).push(f); } },
      Marker: class { setMap() {} addListener() {} }, Size: class {}, InfoWindow: class { open() {} close() {} } }};
  }, [C]);
  await pg.goto('http://localhost:8765/?grid', {waitUntil: 'domcontentloaded'}); await pg.waitForTimeout(1500);
  const labels = await pg.$$eval('#bplaces button', bs => bs.map(x => x.textContent)); console.log('place buttons:', labels);
  await pg.click('#bplaces button >> text=' + (which === 'machu-picchu' ? 'Machu Picchu' : 'Anhinga')); await pg.waitForTimeout(3500);
  const sum = () => pg.evaluate(() => ({place: PLACE && PLACE.name, on: IM.on, actors: IM.actors.length, byWhere: IM.actors.reduce((o, a) => (o[a.where || a.mode] = (o[a.where || a.mode] || 0) + 1, o), {}),
    shown: IM.actors.filter(a => a.el.style.display !== 'none').map(a => a.slug + ':' + (a.where || a.mode)), live: IM.actors.filter(a => a.live).map(a => a.slug.slice(0,12) + '@' + a.along.toFixed(1) + '/' + a.leg.pts.length), spots: Object.keys(IM.spots).length, pid: IM.pid, station: IM.station && IM.station.id,
    where: document.getElementById('svwhere').textContent.slice(0, 90), count: document.getElementById('svcount').textContent.slice(0, 80), msg: document.getElementById('svmsg').hidden ? '' : document.getElementById('svmsg').textContent}));
  console.log('opened:', JSON.stringify(await sum()));
  await pg.screenshot({path: which + '_1.jpg', quality: 70, type: 'jpeg'});
  for (const id of ['P1', 'P3', 'P2']) { await pg.evaluate(id => window.__pano.setPano(id), id); await pg.waitForTimeout(900); const s = await sum(); console.log(id, 'live:', s.live.join(' ') || '-', '| shown:', s.shown.length); }
  if (which === 'machu-picchu') { console.log('debug put:', await pg.evaluate(() => { placeDebug.put('llama', IM.pano.getPov().heading + 12, -9, 14); placeDebug.put('mountain-viscacha', IM.pano.getPov().heading - 14, -4, 6); return JSON.stringify(placeDebug.here()); })); await pg.waitForTimeout(600); await pg.screenshot({path: which + '_2.jpg', quality: 70, type: 'jpeg'}); }
  const el = await pg.$('#svfx img.fx:not([style*="display: none"])'); if (el) { await el.click({force: true}); await pg.waitForTimeout(700); console.log('card:', (await pg.$eval('#svcard', c => c.hidden ? 'HIDDEN' : c.innerText.replace(/\n+/g, ' | ').slice(0, 420)))); }
  await pg.click('#svexit'); await pg.waitForTimeout(300); console.log('closed:', await pg.evaluate(() => [IM.on, document.getElementById('sv').hidden, IM.actors.length].join()));
  console.log(errs.length ? errs.join('\n') : 'no page errors'); await b.close(); srv.close();
})().catch(e => { console.error('TEST FAILED', e); process.exit(1); });
