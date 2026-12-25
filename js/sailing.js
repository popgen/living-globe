// Local coordinates in metres. Bow faces -Z. The shore position stays intact while sailing.
function sailing(scene, P, wet, height, limit, keys, walkButton) {
  const T = THREE, ship = new T.Group();
  const paint = color => new T.MeshStandardMaterial({color, roughness:.64, side:T.DoubleSide});
  const navy = paint(0x152c3b), teak = paint(0xa46738), cream = paint(0xf6ebd4), line = paint(0x51453d);
  function mesh(geo, mat, x=0, y=0, z=0) {
    const o = new T.Mesh(geo,mat);
    o.position.set(x,y,z); ship.add(o);
    return o;
  }
  function spar(a,b,r,mat) {
    const v = new T.Vector3(...a), w = new T.Vector3(...b);
    const rod = mesh(new T.CylinderGeometry(r*.85,r,v.distanceTo(w),8),mat);
    rod.position.lerpVectors(v,w,.5);
    rod.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),w.sub(v).normalize());
  }
  // Loft a curved hull through cross sections with a raised bow and inset deck.
  const width = t => 3.25*Math.pow(Math.sin(Math.PI*t),.78)*(.76+.46*t);
  function surface(mat, fn, n=40, m=12) {
    const g = new T.PlaneGeometry(1,1,n,m), p=g.attributes.position;
    for(let j=0;j<=m;j++) for(let i=0;i<=n;i++)
      p.setXYZ(j*(n+1)+i,...fn(i/n,j/m));
    g.computeVertexNormals();
    mesh(g,mat);
  }
  const sheer = t => 1.72+.74*(1-t)**5+.28*t**6;
  surface(navy,(t,u)=>[width(t)*Math.cos(Math.PI*u),sheer(t)-3.3*Math.sin(Math.PI*u)*Math.min(1,Math.sin(Math.PI*t)*4),22*t-11]);
  surface(teak,(t,u)=>[width(t)*(2*u-1),sheer(t),22*t-11]);
  for(const sign of [-1,1]){
    surface(cream,(t,u)=>[sign*(width(t)+.012),sheer(t)-.14*u,22*t-11]);
    for(let i=1;i<12;i++) {
      const t=i/12;
      spar([sign*width(t),sheer(t),22*t-11],[sign*width(t),sheer(t)+.7,22*t-11],.032,cream);
    }
    surface(line,(t,u)=>[sign*width(t),sheer(t)+.7-.035*u,22*t-11]);
    spar([0,20,-2],[sign*3,1.8,1],.035,line);
  }
  spar([0,1,-2],[0,21,-2],.18,teak);
  spar([0,3.7,-2],[.2,3.9,7.6],.11,teak);
  spar([0,20,-2],[0,2.2,-11],.043,line);
  spar([0,21,-2],[0,2,10],.035,line);
  for(const end of [-8.7,9.4]){
    surface(cream,(t,u)=>[1.55*(1-t)*Math.sin(Math.PI*u),3.95+15.8*t+.3*u,-2+end*u*(1-t)]);
  }
  mesh(new T.BoxGeometry(3.3,1.22,4.8),cream,0,2.2,2.8);
  mesh(new T.BoxGeometry(3.36,.43,4.85),navy,0,2.47,2.8);
  mesh(new T.BoxGeometry(3.7,.16,5.2),teak,0,2.91,2.8);
  ship.visible=false;
  scene.add(ship);

  let aboard=false, speed=0, heading=0, lastX=Infinity, lastZ=Infinity, turn=0;
  const ui=document.createElement('div');
  ui.style.cssText='position:absolute;left:12px;top:56px;display:flex;gap:5px;flex-wrap:wrap;max-width:95%';
  function button(label) {
    const b=document.createElement('button');
    b.className='pill'; b.textContent=label; b.style.touchAction='none'; ui.append(b);
    return b;
  }
  const board=button('Board ship'), left=button('↶ Port'), right=button('Starboard ↷');
  for(const [b,d] of [[left,-1],[right,1]]) {
    b.onpointerdown=e=>{ b.setPointerCapture(e.pointerId); turn=d; };
    b.onlostpointercapture=()=>{turn=0;};
  }
  $('ground').append(ui);
  function clear(x,z,r=13) {
    if(Math.abs(x)+r>=limit || Math.abs(z)+r>=limit || !wet(x,z)) return false;
    for(let i=0;i<16;i++){
      const a=i*Math.PI/8;
      if(!wet(x+r*Math.sin(a),z+r*Math.cos(a))) return false;
    }
    return true;
  }
  function dock() {
    lastX=P.x; lastZ=P.z;
    ship.visible=false;
    for(let r=32;r<=58;r+=6) for(let i=0;i<32;i++){
      const a=P.yaw+.32+(i%2?-1:1)*Math.ceil(i/2)*Math.PI/16;
      const x=P.x-r*Math.sin(a), z=P.z-r*Math.cos(a);
      if(!clear(x,z) || !clear(x,z,23)) continue;
      ship.position.set(x,height(x,z),z);
      heading=a+1.18;
      ship.visible=true;
      return;
    }
  }
  function layout(){
    ui.style.display=ship.visible?'flex':'none';
    left.style.display=right.style.display=aboard?'':'none';
    board.textContent=aboard?'Return to shore':'Board ship';
    walkButton.textContent=aboard?'Hold to sail':'Hold to walk';
  }
  board.onclick=()=>{
    if(!ship.visible) return;
    aboard=!aboard; speed=turn=0;
    if(!aboard) dock();
    layout();
  };
  function frame(dt,t,f,s,cam){
    if(!aboard && Math.hypot(P.x-lastX,P.z-lastZ) > (ship.visible?28:4)) {
      dock(); layout();
    }
    if(!ship.visible) return;
    const pos=ship.position;
    if(aboard) {
      heading-=(s||turn)*dt*.62;
      speed+=(f*10-speed)*dt*1.2;
      const x=pos.x-Math.sin(heading)*speed*dt,z=pos.z-Math.cos(heading)*speed*dt;
      if(clear(x,z)) {pos.x=x; pos.z=z;} else speed=0;
    }
    pos.y=height(pos.x,pos.z)+.23+Math.sin(t*.86)*.1;
    ship.rotation.set(.012*Math.sin(t),heading,.025*Math.cos(t*.84),'YXZ');
    if(aboard) {
      cam.position.set(pos.x+Math.sin(heading+.39)*35,pos.y+11,pos.z+Math.cos(heading+.39)*35);
      cam.lookAt(pos.x,pos.y+8,pos.z);
    }
  }
  return {frame,ship,get aboard(){return aboard;},dispose(){
    ui.remove(); walkButton.textContent='Hold to walk';
    ship.children.forEach(o=>o.geometry.dispose());
    for(const mat of [cream,teak,navy,line]) mat.dispose();
    scene.remove(ship);
  }};
}
