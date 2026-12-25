/* Panorama environmental layers. Authored angular anchors, never random scenery placement. */
const LivingEnvironment = (() => {
  const rad = Math.PI/180;
  function project(anchor, camera) {
    const h=(anchor.heading-camera.heading)*rad, p=anchor.pitch*rad, q=camera.pitch*rad;
    const x=Math.sin(h)*Math.cos(p), z=Math.cos(h)*Math.cos(p), y=Math.sin(p);
    const depth=z*Math.cos(q)+y*Math.sin(q);
    if(depth<=.05) return null;
    const f=camera.width/2/Math.tan(camera.fov*rad/2);
    return {x:camera.width/2+f*x/depth,y:camera.height/2-f*(y*Math.cos(q)-z*Math.sin(q))/depth,scale:f/depth};
  }
  function motion(t, phase=0, strength=1) {
    const gust=.55+.25*Math.sin(t*.37)+.2*Math.sin(t*.13+1);
    return {sway:strength*gust*(Math.sin(t*1.7+phase)+.28*Math.sin(t*3.1+phase)),
      mist:.5+.5*Math.sin(t*.11+phase), light:.5+.5*Math.sin(t*.19+phase)};
  }
  function mount(container, getCamera, layers, options={}) {
    const root=document.createElement('div');
    root.style.cssText='position:absolute;inset:0;overflow:hidden;pointer-events:none';
    root.setAttribute('aria-hidden','true'); container.append(root);
    const reduced=typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;
    const nodes=layers.filter(a=>a.src&&Number.isFinite(a.heading)&&Number.isFinite(a.pitch)&&a.width>0&&a.height>0).map(a=>{
      const el=document.createElement('img'); el.src=a.src; el.alt=''; el.draggable=false;
      el.style.cssText='position:absolute;left:0;top:0;pointer-events:none;transform-origin:50% 100%;display:none';
      root.append(el); return {a,el};
    });
    let frame=0, stopped=false;
    function tick(now) {
      if(stopped)return;
      frame=requestAnimationFrame(tick);
      const c=getCamera(); if(!c||!c.width||!c.height||!(c.fov>0&&c.fov<180))return;
      for(const {a,el} of nodes){
        const v=(!a.pano||a.pano===c.pano)?project(a,c):null;
        if(!v){el.style.display='none';continue;}
        const w=v.scale*Math.tan(a.width*rad),h=v.scale*Math.tan(a.height*rad);
        if(v.x+w<0||v.x-w>c.width||v.y+h<0||v.y-h>c.height){el.style.display='none';continue;}
        const m=motion(now/1000,a.phase||0,reduced?0:(options.wind??1));
        const base=a.opacity??1;
        const mist=a.kind==='mist',water=a.kind==='water';
        const sway=mist||water?0:m.sway*(a.sway??2);
        el.style.display='block';el.style.width=w+'px';el.style.height=h+'px';
        el.style.opacity=String(Math.max(0,Math.min(1,base*(reduced?1:mist?.65+.35*m.mist:water?.85+.15*m.light:1))));
        el.style.transform='translate('+ (v.x-w/2)+'px,'+(v.y-h*(a.anchorY??1))+'px) rotate('+sway+'deg)';
        el.style.filter='brightness('+(reduced?1:.97+.06*m.light)+')';
      }
    }
    frame=requestAnimationFrame(tick);
    return ()=>{stopped=true;cancelAnimationFrame(frame);root.remove();};
  }
  return {project,motion,mount};
})();
if(typeof module!=='undefined')module.exports=LivingEnvironment;
