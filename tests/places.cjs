// Checks every place file: it loads, every kind has a cutout and a note, and every cutout file exists with the stated size class.
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
global.LivingPlaces = require(path.join(root, 'js/places.js'));
require(path.join(root, 'assets/places/index.js'));
let failed = 0; const fail = m => { failed++; console.error('FAIL ' + m); };
for (const p of LivingPlaces.index) {
  require(path.join(root, 'assets/places', p.id, 'place.js'));
  LivingPlaces.load(p.id).then(def => {
    const cuts = def.cutouts || JSON.parse(fs.readFileSync(path.join(root, def.manifest), 'utf8'));
    const slugs = new Set(cuts.map(m => m.slug || m.id.replace(/-\d+$/, '')));
    for (const k in def.kinds) { if (!slugs.has(k)) fail(p.id + ': kind ' + k + ' has no cutout'); if (!(def.notes || {})[k]) fail(p.id + ': kind ' + k + ' has no note'); }
    for (const m of cuts) { if (!fs.existsSync(path.join(root, def.base + m.file))) fail(p.id + ': missing file ' + def.base + m.file); if (!m.attribution || !m.license) fail(p.id + ': ' + m.id + ' lacks a credit or licence'); if (!(m.w > 0 && m.h > 0)) fail(p.id + ': ' + m.id + ' lacks a size'); }
    for (const s of def.stations || []) for (const c of s.cast || []) { if (!slugs.has(c.kind) || !def.kinds[c.kind]) fail(p.id + ': viewpoint ' + s.id + ' places unknown kind ' + c.kind); if (!Array.isArray(c.at) || c.at.length !== 3) fail(p.id + ': viewpoint ' + s.id + ' has a bad position for ' + c.kind); }
    console.log(p.id + ': ' + Object.keys(def.kinds).length + ' kinds, ' + cuts.length + ' cutouts, ' + (def.stations || []).length + ' viewpoints');
  }).catch(e => fail(p.id + ': ' + e.message));
}
process.on('exit', () => { if (failed) process.exitCode = 1; else console.log('places ok'); });
