const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

function load() {
  const context = {console, Math};
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(require.resolve('../js/ground-homestead.js'), 'utf8'), context);
  return context;
}

function tree(name, form, w) {
  return {form, w, it: {taxon: {preferred_common_name: name}}};
}

test('a pine wood builds a pine house', () => {
  const ctx = load();
  const mats = ctx.homesteadMaterials({trees: [tree('Pine', 'conifer', 8), tree('Oak', 'round', 2)]}, {id: 'boreal', ground: 'soil'});
  assert.equal(mats.house, 'Pine house');
  assert.equal(mats.style, 'logs');
  assert.equal(mats.wood, 'Pine');
  const lodgepole = ctx.homesteadMaterials({trees: [tree('lodgepole pine', 'conifer', 9)]}, {id: 'temperate_forest', ground: 'soil'});
  assert.equal(lodgepole.house, 'Lodgepole Pine house');
});

test('palms, desert, and ice use local building materials', () => {
  const ctx = load();
  const palm = ctx.homesteadMaterials({trees: [tree('Coconut palm', 'palm', 5)]}, {id: 'rainforest', ground: 'soil'});
  const desert = ctx.homesteadMaterials({trees: []}, {id: 'desert', ground: 'sand'});
  const ice = ctx.homesteadMaterials({trees: []}, {id: 'ice', ground: 'ice'});
  assert.equal(palm.house, 'Coconut Palm hut');
  assert.equal(palm.style, 'thatch');
  assert.equal(desert.house, 'Adobe house');
  assert.equal(ice.house, 'Snow shelter');
});
