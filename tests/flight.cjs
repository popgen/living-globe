const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const flight = vm.runInNewContext(fs.readFileSync('js/immersive.js','utf8')+'\ntrailFlight', {$: () => ({})});
for (const mode of ['flutter','dart']) {
  const a = {mode,ph:1.77,d:3,h0:100};
  let prev = flight(a,0);
  for (let frame=1;frame<=7200;frame++) {
    const v = flight(a,frame/60);
    assert(Object.values(v).every(Number.isFinite));
    assert(Math.abs(v.heading-prev.heading)<1);
    assert(Math.abs(v.pitch-prev.pitch)<1);
    assert(v.distance>2 && v.distance<4);
    prev = v;
  }
}
const stub = () => ({style:{},children:[],append(...nodes){this.children.push(...nodes)}});
// The notes and file prefix now come from the place file, so load the Anhinga Trail place before checking its cards
const api = vm.runInNewContext(fs.readFileSync('js/immersive.js','utf8')+'\n({trailInfo,usePlace})',{
  $:stub,document:{createElement:stub},fetch:async()=>({ok:false})
});
global.LivingPlaces = require('../js/places.js');
require('../assets/places/anhinga-trail/place.js');
LivingPlaces.load('anhinga-trail').then(place => {
  api.usePlace(place);
  for(const m of require('../assets/wildlife/manifest.json')){
    const [photo,note,,link] = api.trailInfo(m).children;
    assert(note.textContent.length>40,m.id);
    assert(link.href.endsWith('/'+m.taxon_id));
    photo.onerror();
    assert(photo.src.endsWith(m.file));
  }
}).catch(e => { console.error(e); process.exitCode = 1; });
