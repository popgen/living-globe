// Headless check for the creature motion library. Run from the repository root:
//   node tests/creature-motion.cjs            loads tests/creature-motion.html from disk and checks every rigged animal
//   node tests/creature-motion.cjs --bundle   rebuilds assets/creature-rigs/rigs.js from the *.json rigs (run after editing a rig)
// Needs the Playwright that is already installed (require('playwright')); installs nothing.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const rigDir = path.join(root, 'assets', 'creature-rigs');

function bundleText() {
  const out = {};
  for (const f of fs.readdirSync(rigDir).filter(f => f.endsWith('.json')).sort()) { const j = JSON.parse(fs.readFileSync(path.join(rigDir, f), 'utf8')); assert.equal(j.id + '.json', f, 'rig id must match its file name: ' + f); out[j.id] = j; }
  return '// Generated from the *.json files in this folder by: node tests/creature-motion.cjs --bundle\n' +
    '// A page opened straight from disk cannot fetch() JSON, so it loads the rigs through this script instead. Do not edit by hand.\n' +
    'CreatureMotion.define({\n' + Object.keys(out).map(k => JSON.stringify(k) + ': ' + JSON.stringify(out[k])).join(',\n') + '\n});\n';
}
if (process.argv.includes('--bundle')) {
  fs.writeFileSync(path.join(rigDir, 'rigs.js'), bundleText());
  console.log('wrote assets/creature-rigs/rigs.js');
  process.exit(0);
}

(async () => {
  // 1. the bundle the page loads is the JSON rigs, unchanged
  assert.equal(fs.readFileSync(path.join(rigDir, 'rigs.js'), 'utf8'), bundleText(), 'assets/creature-rigs/rigs.js is stale: run node tests/creature-motion.cjs --bundle');
  // 2. the library defines one global and nothing else
  const before = new Set(Object.keys(globalThis));
  const vm = require('node:vm'), ctx = {}; vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(path.join(root, 'js', 'creature-motion.js'), 'utf8'), ctx);
  assert.deepEqual(Object.keys(ctx), ['CreatureMotion'], 'js/creature-motion.js must define exactly one global');
  assert.deepEqual(Object.keys(globalThis).filter(k => !before.has(k)), []);

  const { chromium } = require('playwright');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1300, height: 900 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push('page error: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|ERR_FILE_NOT_FOUND/.test(m.text())) errors.push('console error: ' + m.text()); });
  await page.goto('file://' + path.join(root, 'tests', 'creature-motion.html'));
  await page.waitForFunction('window.CM_DEMO && window.CM_DEMO.cards.length > 0');
  await page.evaluate(() => window.CM_DEMO.ready);
  const cards = await page.evaluate(() => window.CM_DEMO.cards.map(k => ({ id: k.id, ok: k.ok, plain: !!k.plain, behaviours: k.c.behaviours || [], model: k.c.asset ? k.c.asset.rig.model : '', tris: k.c.asset ? k.c.asset.tris : 0 })));
  const present = cards.filter(c => c.ok && !c.plain), missing = cards.filter(c => !c.ok);
  assert(present.length >= 12, 'expected at least 12 rigged animals with their image present, found ' + present.length);

  // 3. every rigged animal, in every behaviour it offers: the frame is not empty, and two moments differ
  const shot = id => page.locator(`.card[data-id="${id}"] .slot`).screenshot();
  let checked = 0;
  for (const c of cards.filter(c => c.ok)) {
    await page.evaluate(id => { const k = window.CM_DEMO.cards.find(k => k.id === id); k.c.el.style.visibility = 'hidden'; }, c.id);
    const blank = await shot(c.id);
    await page.evaluate(id => { const k = window.CM_DEMO.cards.find(k => k.id === id); k.c.el.style.visibility = ''; }, c.id);
    for (const b of c.plain ? [''] : c.behaviours) {
      await page.evaluate(([id, b]) => { const d = window.CM_DEMO, k = d.cards.find(k => k.id === id); if (b) k.sel.value = b; d.seek(d.t + 1.0); }, [c.id, b]);
      const a1 = await shot(c.id);
      assert(!a1.equals(blank), `${c.id} ${b}: nothing was drawn`);
      if (c.plain) { checked++; continue; }
      // a slow animal (a basking alligator) changes little in a moment, so look again a little later before failing
      let moved = false;
      for (const step of [.137, .61, 1.9]) { await page.evaluate(s => window.CM_DEMO.seek(window.CM_DEMO.t + s), step); if (!(await shot(c.id)).equals(a1)) { moved = true; break; } }
      assert(moved, `${c.id} ${b}: the picture did not change over time`);
      const frames = await page.evaluate(id => window.CM_DEMO.cards.find(k => k.id === id).c.frames, c.id);
      assert(frames > 0);
      checked++;
    }
  }

  // 4. seventy at once. Headless Chromium draws on the CPU, so this is a floor, not what a phone or laptop GPU will do.
  await page.evaluate(() => { window.CM_DEMO.paused = false; });
  const r = await page.evaluate(() => window.CM_DEMO.runStress(70, 4));
  assert(r.fps > 0 && Number.isFinite(r.ms));
  assert.deepEqual(errors, [], errors.join('\n'));
  await browser.close();

  console.log(`rigged animals drawn and moving: ${present.length} (${present.map(c => c.id).join(', ')})`);
  if (missing.length) console.log(`skipped, image not on this branch: ${missing.map(c => c.id).join(', ')}`);
  console.log(`behaviours checked: ${checked}; mesh triangles per animal: ${Math.min(...present.map(c => c.tris))} to ${Math.max(...present.map(c => c.tris))}`);
  console.log(`stress test, ${r.n} animals (${r.triangles} triangles): ${r.fps.toFixed(1)} frames a second, ${r.ms.toFixed(1)} ms drawing per frame`);
  console.log('note: headless Chromium renders in software; this is not a real GPU figure');
  console.log('creature-motion: ok');
})().catch(e => { console.error(e); process.exit(1); });
