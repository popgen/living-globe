// Two CC0 observation photographs from Laguna Azul. Position is illustrative.
function shoreLife(scene, P, height, wet, token, targets) {
  const T = THREE;
  const origin = {...P};
  const objects = [];
  async function cutout(id, name, taxon, observation, bounds, outline, placements) {
    const src = 'https://inaturalist-open-data.s3.amazonaws.com/photos/'+id+'/medium.jpg';
    const image = await gimg(src);
    if (token !== G.token) return;
    const [left,top,w,h] = bounds;
    const canvas = document.createElement('canvas');
    canvas.width=w; canvas.height=h;
    const ctx=canvas.getContext('2d');
    ctx.translate(-left,-top);
    ctx.clip(new Path2D(outline));
    ctx.drawImage(image,0,0,image.width>image.height?500:375,image.width>image.height?375:500);
    const shaded = typeof blendCanvas === 'function' ? blendCanvas(canvas, [86, 112, 62], name !== 'Ardea alba') : canvas;
    const map = new T.CanvasTexture(shaded);
    map.colorSpace=T.SRGBColorSpace;
    const mat=new T.SpriteMaterial({map,alphaTest:name === 'Ardea alba' ? .22 : .04,transparent:true,toneMapped:true});
    for (const [side,forward,size] of placements) {
      const x=origin.x+side*Math.cos(origin.yaw)-forward*Math.sin(origin.yaw);
      const z=origin.z-side*Math.sin(origin.yaw)-forward*Math.cos(origin.yaw);
      const sprite = new T.Sprite(mat);
      sprite.center.set(.5,0);
      sprite.scale.set(size*w/h,size,1);
      const base = height(x,z)+(wet(x,z) ? .25 : 0);
      sprite.position.set(x, base-.02, z);
      sprite.userData.it={taxon:{id:taxon,name},reference:observation};
      scene.add(sprite); targets.push(sprite); objects.push(sprite);
      if (typeof contactShadowMesh === 'function') {
        const shadow = contactShadowMesh(T, size * (name === 'Ardea alba' ? 1.05 : 0.8));
        shadow.position.set(x - 0.08, base + (wet(x, z) ? 0.08 : 0.03), z + 0.05);
        scene.add(shadow); objects.push(shadow);
      }
    }
  }
  const patches=[];
  for(let i=0;i<25;i++){
    const u=i*2.39996, r=Math.sqrt((i+.5)/25);
    patches.push([2.28+Math.cos(u)*1.24*r,4.5+Math.sin(u)*.81*r,.19+.11*Math.cos(i)]);
  }
  const bird=cutout(590837186,'Ardea alba',144455,326249140,[244,66,103,183],
    'M246 75 L271 68 Q278 68 280 85 Q286 93 282 124 L284 166 Q283 183 302 190 Q332 208 345 237 L319 229 L331 244 L327 244 L313 228 L304 225 L304 248 L300 248 L297 224 Q273 217 273 199 L277 153 L278 99 Q278 80 268 79 Z',
    [[2.1,4.5,1.02]]);
  const plants=cutout(630305080,'Myriophyllum aquaticum',60202,345830608,[25,193,288,192],
    'M25 380 L33 263 L49 281 L58 232 L79 249 L92 203 L112 244 L126 217 L138 260 L154 221 L178 237 L195 198 L207 242 L225 210 L235 266 L262 221 L271 259 L298 245 L310 377 Z',patches);
  Promise.allSettled([bird,plants]);
  return () => {
    for (const material of new Set(objects.map(o=>o.material))) {
      if (material.map) material.map.dispose(); material.dispose();
    }
    objects.forEach(o => { if (o.geometry) o.geometry.dispose(); });
    objects.forEach(o=>scene.remove(o));
  };
}
