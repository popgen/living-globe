// Walkable places as data. Each place lives in assets/places/<id>/place.js and describes where it is, which animals
// are cut out for it, how they behave and the hand-placed viewpoints. Adding a place means adding that folder and one
// line in assets/places/index.js; nothing in js/ changes. Script tags, not fetch, so it also works opened from disk.
// Owner: Claude (visuals and wildlife).
const LivingPlaces = (() => {
  const index = [], defs = {}, pending = {};
  // Called by assets/places/index.js with [{id, label, name, lat, lng}]
  function list(items) { for (const it of items) if (it && it.id && !index.some(x => x.id === it.id)) index.push(it); }
  // Called by assets/places/<id>/place.js
  function define(id, def) { defs[id] = Object.assign({id}, def); }
  function load(id) {
    if (defs[id]) return Promise.resolve(defs[id]);
    if (!pending[id]) pending[id] = new Promise((res, rej) => {
      const s = document.createElement('script'); s.src = 'assets/places/' + encodeURIComponent(id) + '/place.js';
      s.onload = () => defs[id] ? res(defs[id]) : rej(new Error('Place file did not define ' + id));
      s.onerror = () => { delete pending[id]; rej(new Error('Could not load place ' + id)); };
      document.head.append(s);
    });
    return pending[id];
  }
  return {index, list, define, load};
})();
if (typeof module !== 'undefined') module.exports = LivingPlaces;
