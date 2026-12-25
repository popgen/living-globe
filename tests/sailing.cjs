// Test-only dependency: npm install --no-save three@0.160.0
// node --test tests/sailing.cjs
const test = require('node:test');
const assert = require('node:assert/strict');
const THREE = require('three');
const vm = require('node:vm');
const fs = require('node:fs');
const source = fs.readFileSync(require.resolve('../js/sailing.js'),'utf8');

function setup(wet) {
  const root = {append(node){this.ui=node;}};
  const document = {createElement:()=>({
    style:{}, children:[], dataset:{},
    append(child){this.children.push(child);},
    setAttribute(){},
    getContext(){return null;},
    remove(){root.ui=null;}
  })};
  const context = vm.createContext({THREE,document,$:()=>root});
  vm.runInContext(source,context);
  const person = {x:0,z:0,yaw:0}, camera = new THREE.PerspectiveCamera();
  const scene = new THREE.Scene();
  const boat = context.sailing(scene,person,wet,()=>0,150,{},document.createElement());
  const step = (f=0,s=0)=>boat.frame(.05,1,f,s,camera);
  step();
  return {boat,person,step,root,scene};
}

test('dry land and a small pond do not trigger a ship',()=>{
  for(const wet of [()=>false,(x,z)=>Math.hypot(x,z+32)<10]){
    const {boat,root}=setup(wet);
    assert.equal(boat.ship.visible,false);
    assert.equal(root.ui.style.display,'none');
    boat.dispose();
  }
});

test('walking to shore, boarding, steering, stopping at the boundary and returning',()=>{
  const {boat,person,step,root,scene}=setup((x,z)=>z < -65);
  assert.ok(!boat.ship.visible);
  person.z=-64;
  step();
  assert.ok(boat.ship.visible);
  const board=root.ui.children[0];
  board.onclick();
  assert.ok(boat.aboard);
  assert.equal(typeof boat.heading,'number');
  const start=boat.ship.position.clone(), angle=boat.ship.rotation.y;
  for(let i=0;i<48;i++) step(1,1);
  assert.ok(boat.aboard);
  assert.notEqual(boat.ship.rotation.y,angle);
  assert.ok(boat.ship.position.distanceTo(start)>5);
  for(let i=0;i<800;i++){
    step(1);
    const {x,z}=boat.ship.position;
    assert.ok(z < -78 && z > -137 && Math.abs(x)<137);
  }
  board.onclick();
  assert.ok(!boat.aboard);
  assert.equal(person.z,-64);
  boat.dispose();
  assert.equal(root.ui,null);
  assert.equal(scene.children.length,0);
});
