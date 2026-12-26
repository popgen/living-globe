const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

function load() {
  const context = {console, Math};
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(require.resolve('../js/ground-worldmap.js'), 'utf8'), context);
  return context;
}

test('local stand coordinates convert back to latitude and longitude', () => {
  const ctx = load();
  const lat = -6.7, lng = -76.222, Z = 14, n = 2 ** Z, S = 768;
  const fx = (lng + 180) / 360 * n;
  const fy = (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * n;
  const tx = Math.floor(fx) - 1, ty = Math.floor(fy) - 1;
  const mpp = 40075016.686 * Math.cos(lat * Math.PI / 180) / n / 256;
  const size = S * mpp;
  const px0 = (fx - tx) * 256, py0 = (fy - ty) * 256;
  const x = (px0 / (S - 1) - 0.5) * size;
  const z = (py0 / (S - 1) - 0.5) * size;
  const back = ctx.groundLocalToLatLng(x, z, {S, size, tx, ty, n});
  assert.ok(Math.abs(back.lat - lat) < 0.002, 'lat ' + back.lat);
  assert.ok(Math.abs(back.lng - lng) < 0.002, 'lng ' + back.lng);
});

test('facing north reads as heading 0 and turning updates the heading', () => {
  const ctx = load();
  assert.equal(Math.round(ctx.groundHeadingDeg(0)), 0);
  assert.equal(Math.round(ctx.groundHeadingDeg(-Math.PI / 2)), 90);
  assert.equal(Math.round(ctx.groundHeadingDeg(Math.PI / 2)), 270);
});
