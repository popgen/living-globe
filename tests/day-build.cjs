// node --test tests/day-build.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

function load(file) {
  const context = {console, Math, Float32Array, document: {createElement() { return {style: {}, append() {}, setAttribute() {}}; }, getElementById() { return null; }}};
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(require.resolve(file), 'utf8'), context);
  return context;
}

test('desert and forest get different building materials', () => {
  const ctx = load('../js/ground-build.js');
  const desert = ctx.blockPalette({id: 'desert', ground: 'sand'}).map(p => p.id);
  const forest = ctx.blockPalette({vegetation: 'forest'}).map(p => p.id);
  assert.equal(desert.join(','), 'sand,stone,wood,dirt');
  assert.equal(forest.join(','), 'grass,dirt,wood,stone');
});

test('day cycle helpers are present', () => {
  const src = fs.readFileSync(require.resolve('../js/ground-day.js'), 'utf8');
  assert.match(src, /function createDayCycle/);
  assert.match(src, /Night/);
  assert.match(src, /CYCLE = 480/);
});
