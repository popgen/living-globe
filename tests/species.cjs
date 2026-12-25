// node --test tests/species.cjs — run the classic script without network or WebGL.
const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const source = fs.readFileSync(require.resolve('../js/globe.js'), 'utf8');

function panel() {
  let now = 1000;
  const calls = [], nodes = {}, responses = [];
  const node = () => ({dataset:{}, children:[], append(){}, setAttribute(){}, replaceChildren(){}});
  const context = vm.createContext({
    window:{maplibregl:{}, addEventListener(){}},
    document:{createElement:node, getElementById:id => nodes[id] ??= node()},
    maplibregl:{
      Map:class { addControl(){} on(){} getZoom(){return 1} getCenter(){return {}} },
      NavigationControl:class {}, AttributionControl:class {}
    },
    Date:{now:()=>now, parse:Date.parse}, AbortController, setTimeout, clearTimeout,
    fetch:async url => {
      calls.push(url);
      return responses.shift() ?? {ok:true, json:async()=>({results:[]})};
    }
  });
  vm.runInContext(source,context);
  return {calls, responses, context, nodes, advance:ms=>now+=ms,
    get:(lat=1, signal=new AbortController().signal) =>
      context.lookup({q:'iconic_taxa=Aves'},lat,2,3,signal)};
}

test('exact query reuse, nearby locations and expiry',async()=>{
  const p=panel();
  await p.get();
  await p.get();
  assert.equal(p.calls.length,1);
  p.advance(1200);
  await p.get(1.001);
  p.advance(900001);
  await p.get();
  assert.equal(p.calls.length,3);
});

test('oldest of 65 queries is evicted',async()=>{
  const p=panel();
  for(let i=0;i<65;i++){ await p.get(i); p.advance(1200); }
  await p.get(0);
  assert.equal(p.calls.length,66);
});

test('429 pauses requests, superseded work cancels and failures are not cached',async()=>{
  const p=panel();
  p.responses.push({status:429,headers:{get:()=>'30'}},{ok:false,status:503});
  await assert.rejects(p.get(),/rate limit/);
  p.advance(5000);
  const controller=new AbortController();
  const queued=p.get(1,controller.signal);
  controller.abort();
  await assert.rejects(queued,{name:'AbortError'});
  assert.equal(p.calls.length,1);
  p.advance(25000);
  await assert.rejects(p.get(),/503/);
  p.advance(1200);
  await p.get();
  assert.equal(p.calls.length,3);
});

test('a superseded empty response cannot start a wider search',async()=>{
  const p=panel();
  vm.runInContext(`
    map.getZoom = () => 12;
    map.getBounds = () => ({getEast:()=>1,getWest:()=>0});
    map.getCenter = () => ({lat:1,lng:2});
  `,p.context);
  let finish;
  p.responses.push({ok:true,json:()=>new Promise(resolve=>{finish=resolve})});
  const old=p.context.refresh();
  await new Promise(resolve=>setImmediate(resolve));
  vm.runInContext('map.getZoom = () => 1',p.context);
  await p.context.refresh();
  finish({results:[]});
  await old;
  assert.equal(p.calls.length,1);
  assert.equal(p.nodes.title.textContent,'What lives here');
});
