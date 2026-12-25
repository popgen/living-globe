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
const info = vm.runInNewContext(fs.readFileSync('js/immersive.js','utf8')+'\ntrailInfo',{
  $:stub,document:{createElement:stub},fetch:async()=>({ok:false})
});
for(const m of require('../assets/wildlife/manifest.json')){
  const [photo,note,,link] = info(m).children;
  assert(note.textContent.length>40,m.id);
  assert(link.href.endsWith('/'+m.taxon_id));
  photo.onerror();
  assert(photo.src.endsWith(m.file));
}
