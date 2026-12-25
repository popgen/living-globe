// Walk-around ground view: terrain mesh, water, vegetation placement, wildlife. Owner: Claude (visuals and wildlife).
// ---------- Ground view: real terrain + satellite drape + locally recorded species ----------
const G = {run:false};
const gimg = url => new Promise((res, rej) => { const i = new Image(); i.crossOrigin = 'anonymous'; i.onload = () => res(i); i.onerror = () => rej(new Error('tile')); i.src = url; });
const gmsg = t => { $('gmsg').textContent = t; $('gmsg').hidden = !t; };

async function enterGround(lat, lng) {
  G.lat = lat; G.lng = lng;
  if (G.run) return;
  if (!window.THREE) { $('status').textContent = 'The 3D engine did not load. Check the connection and reload.'; return; }
  $('ground').hidden = false; $('gcard').hidden = true; $('gtag').hidden = true; gmsg('Building the terrain from elevation data…');
  G.run = true; G.token = {};
  const token = G.token;
  const photos = typeof habitatPhotos === 'undefined' ? {} : habitatPhotos;
  const materials = Promise.all(['sky','grass_path_2','bark_willow'].map(key =>
    photos[key] ? gimg(photos[key]).catch(() => null) : null));
  try {
    const Z = 14, n = 2 ** Z, S = 768;
    const fx = (lng + 180) / 360 * n, fy = (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * n;
    const tx = Math.floor(fx) - 1, ty = Math.floor(fy) - 1;
    // elevation
    const hc = document.createElement('canvas'); hc.width = hc.height = S;
    const hx = hc.getContext('2d', {willReadFrequently:true});
    const jobs = [];
    for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++)
      jobs.push(gimg(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${Z}/${tx+i}/${ty+j}.png`).then(im => hx.drawImage(im, i*256, j*256)));
    await Promise.all(jobs);
    if (token !== G.token) return;
    const hd = hx.getImageData(0, 0, S, S).data, H = new Float32Array(S * S);
    for (let p = 0; p < S * S; p++) H[p] = hd[p*4] * 256 + hd[p*4+1] + hd[p*4+2] / 256 - 32768;
    const mpp = 40075016.686 * Math.cos(lat * Math.PI / 180) / n / 256, size = S * mpp;
    // water = cells that are dead flat in the elevation data (lakes and wide rivers)
    const W = new Uint8Array(S * S);
    for (let y = 1; y < S - 1; y++) for (let x = 1; x < S - 1; x++) {
      let lo = 1e9, hi = -1e9;
      for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const v = H[(y+b)*S + x+a]; if (v < lo) lo = v; if (v > hi) hi = v; }
      if (hi - lo < 0.3) W[y*S + x] = 1;
    }
    // Terrarium includes bathymetry. Fill below-sea-level cells connected to an open edge.
    const ocean = [];
    function flood(p) {
      if (H[p] < 0) { H[p] = 0; W[p] = 1; ocean.push(p); }
    }
    for (let i=0; i<S; i++) { flood(i); flood(S*(S-1)+i); flood(i*S); flood(i*S+S-1); }
    while (ocean.length) {
      const p = ocean.pop();
      if (p % S) flood(p-1);
      if (p % S < S-1) flood(p+1);
      if (p >= S) flood(p-S);
      if (p < S*(S-1)) flood(p+S);
    }
    // satellite drape (best effort)
    gmsg('Laying satellite imagery over it…');
    const SS = 1536, sc = document.createElement('canvas'); sc.width = sc.height = SS;
    const sx = sc.getContext('2d', {willReadFrequently:true}); sx.fillStyle = '#4c6b3c'; sx.fillRect(0, 0, SS, SS);
    const sj = [];
    for (let j = 0; j < 6; j++) for (let i = 0; i < 6; i++)
      sj.push(gimg(`https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/15/${ty*2+j}/${tx*2+i}`).then(im => sx.drawImage(im, i*256, j*256)));
    const satOK = (await Promise.allSettled(sj)).some(r => r.status === 'fulfilled');
    if (token !== G.token) return;
    let sd = null; try { sd = sx.getImageData(0, 0, SS, SS).data; } catch (e) {}

    const lim0 = size / 2 - 40;
    const toPx = (x, z) => [ (x / size + .5) * (S - 1), (z / size + .5) * (S - 1) ];
    const hAt = (x, z) => {
      let [px, py] = toPx(x, z); px = Math.max(0, Math.min(S - 1.001, px)); py = Math.max(0, Math.min(S - 1.001, py));
      const x0 = px | 0, y0 = py | 0, ax = px - x0, ay = py - y0, p = y0 * S + x0;
      return (H[p] * (1-ax) + H[p+1] * ax) * (1-ay) + (H[p+S] * (1-ax) + H[p+S+1] * ax) * ay;
    };
    const wet = (x, z) => { const [px, py] = toPx(x, z); const X = Math.round(px), Y = Math.round(py); return X < 0 || Y < 0 || X >= S || Y >= S ? true : !!W[Y*S + X]; };
    const green = (x, z) => { if (!sd || !satOK) return Math.random() < .6; const X = Math.round((x/size+.5)*(SS-1)), Y = Math.round((z/size+.5)*(SS-1)), p = (Y*SS+X)*4; return sd[p+1] > sd[p] * 1.02 && sd[p+1] > sd[p+2]; };

    // start point: the nearest shoreline if water is close, facing the water
    let px0 = (fx - tx) * 256, py0 = (fy - ty) * 256, yaw = 0, best = 1e9, shore = null;
    const R = 90, cx = Math.round(px0), cy = Math.round(py0);
    for (let y = Math.max(2, cy-R); y < Math.min(S-2, cy+R); y++) for (let x = Math.max(2, cx-R); x < Math.min(S-2, cx+R); x++) {
      if (W[y*S+x]) continue;
      let wx = 0, wy = 0, k = 0;
      for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) if (W[(y+b)*S + x+a]) { wx += a; wy += b; k++; }
      if (k < 3) continue;
      const d = (x-cx)**2 + (y-cy)**2;
      if (d < best) { best = d; shore = [x, y, wx, wy]; }
    }
    if (shore) { px0 = shore[0]; py0 = shore[1]; yaw = Math.atan2(-shore[2], -shore[3]); }
    const start = new THREE.Vector3((px0/(S-1) - .5) * size, 0, (py0/(S-1) - .5) * size);
    const zoomX = (((fx - tx) * 256) / (S - 1) - .5) * size, zoomZ = (((fy - ty) * 256) / (S - 1) - .5) * size;

    const [skyImage, pathImage, barkImage] = await materials;
    if (G.token !== token) return;
    function photo(image) {
      const tex = new THREE.Texture(image);
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      tex.anisotropy = 4;
      tex.needsUpdate = true;
      return tex;
    }

    // scene
    const T = THREE, cv = $('gcanvas');
    const ren = new T.WebGLRenderer({canvas: cv, antialias: true});
    ren.setPixelRatio(Math.min(2, devicePixelRatio || 1));
    const scene = new T.Scene(), sky = new T.Color(0xbcd7ea);
    scene.background = sky; scene.fog = new T.Fog(new T.Color(0xcfe2f0), 250, 5200);
    ren.toneMapping = T.ACESFilmicToneMapping; ren.toneMappingExposure = 1.05;
    const dome = skyDome(); scene.add(dome);
    const panorama = skyImage && photo(skyImage);
    if (panorama) {
      panorama.wrapT = T.ClampToEdgeWrapping;
      panorama.colorSpace = T.SRGBColorSpace;
      dome.material.vertexColors = false;
      dome.material.map = panorama;
      dome.material.toneMapped = false;
    }
    const cam = new T.PerspectiveCamera(70, 1, .3, 9000);
    const hemi = new T.HemisphereLight(0xdfeeff, 0x6b7a52, 1.9); scene.add(hemi);
    const sun = new T.DirectionalLight(0xfff0d0, 2.4); sun.position.set(.5, 1, .3); scene.add(sun);

    const N = 384, geo = new T.PlaneGeometry(size, size, N, N); geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) pos.setY(i, hAt(pos.getX(i), pos.getZ(i)));
    geo.computeVertexNormals();
    const stex = new T.CanvasTexture(sc); stex.colorSpace = T.SRGBColorSpace; stex.anisotropy = 8;
    const gmat = new T.MeshLambertMaterial({map: stex}), dtex = pathImage ? photo(pathImage) : groundDetail();
    gmat.onBeforeCompile = sh => { sh.uniforms.detailMap = {value: dtex};
      sh.fragmentShader = 'uniform sampler2D detailMap;\n' + sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n float dfar = smoothstep(40.0, 260.0, gl_FragCoord.z / gl_FragCoord.w);\n diffuseColor.rgb *= mix(texture2D(detailMap, vMapUv * 1400.0).rgb * 1.55, vec3(1.0), dfar);'); };
    // Bake canopy shade once around the populated area.
    const shade = document.createElement('canvas');
    shade.width = shade.height = 1024;
    const brush = shade.getContext('2d');
    brush.fillStyle = 'white'; brush.fillRect(0,0,1024,1024);
    const canopy = new T.CanvasTexture(shade);
    function cast(x,z,r,opacity) {
      const u=512+(x-start.x)*.8, v=512+(z-start.z)*.8;
      const falloff=brush.createRadialGradient(u,v,0,u,v,r);
      falloff.addColorStop(0,'rgba(0,0,0,'+opacity+')');
      falloff.addColorStop(1,'rgba(0,0,0,0)');
      brush.fillStyle=falloff; brush.fillRect(u-r,v-r,2*r,2*r);
    }
    const zoomElev = hAt(zoomX, zoomZ);
    let zoomRgb = null;
    if (sd && satOK) {
      const ZX = Math.max(0, Math.min(SS - 1, Math.round((zoomX / size + .5) * (SS - 1))));
      const ZY = Math.max(0, Math.min(SS - 1, Math.round((zoomZ / size + .5) * (SS - 1))));
      const zp = (ZY * SS + ZX) * 4; zoomRgb = [sd[zp], sd[zp + 1], sd[zp + 2]];
    }
    const slope = Math.hypot(hAt(zoomX + 8, zoomZ) - hAt(zoomX - 8, zoomZ), hAt(zoomX, zoomZ + 8) - hAt(zoomX, zoomZ - 8)) / 16;
    const composition = typeof compositionAt === 'function' ? compositionAt(lat, lng, {elev: zoomElev, rgb: zoomRgb, slope}) : {vegetation:'forest', trees:1, shrubs:1, grass:1, wildlife:true, label:'local ground'};
    G.composition = composition;
    if (composition.tint) gmat.color.setHex(composition.tint);
    if (pathImage && composition.vegetation !== 'none') {
      gmat.onBeforeCompile = shader => {
        shader.uniforms.pathMap = {value:dtex};
        shader.uniforms.shadeMap = {value:canopy};
        shader.fragmentShader = 'uniform sampler2D pathMap, shadeMap;\n' + shader.fragmentShader.replace('#include <map_fragment>', `
          #include <map_fragment>
          vec2 uvPath = vMapUv * ${(size/3.6).toFixed(2)};
          vec3 grit = texture2D(pathMap, uvPath).rgb;
          vec3 patches = texture2D(pathMap, mat2(.37,.29,-.29,.37)*uvPath).rgb;
          float nearLand = 1.0 - smoothstep(12.,95.,gl_FragCoord.z / gl_FragCoord.w);
          vec3 soil = mix(grit,patches,.35);
          vec3 leaf = mix(diffuseColor.rgb, vec3(.17,.22,.064),.46);
          diffuseColor.rgb = mix(diffuseColor.rgb,leaf*pow(soil*2.15,vec3(2.1)),nearLand);
          vec2 local = (vMapUv-.5)*${size.toFixed(3)} - vec2(${start.x.toFixed(3)},${(-start.z).toFixed(3)});
          float shade = texture2D(shadeMap,.5+local/1280.).r;
          diffuseColor.rgb *= .18 + .82*shade;`);
      };
    }
    const groundMesh = new T.Mesh(geo, gmat); scene.add(groundMesh);
    // water sheet, shown only where the mask says water
    const mc = document.createElement('canvas'); mc.width = mc.height = S; const mx = mc.getContext('2d'), mi = mx.createImageData(S, S);
    for (let p = 0; p < S * S; p++) { const v = W[p] ? 255 : 0; mi.data[p*4] = mi.data[p*4+1] = mi.data[p*4+2] = v; mi.data[p*4+3] = 255; }
    mx.putImageData(mi, 0, 0);
    const wnm = waterNormals();
    const hull = new T.Vector3(1e6,0,1e6);
    const wgeo = geo.clone(); wgeo.translate(0, .25, 0);
    const water = new T.Mesh(wgeo, new T.MeshPhongMaterial({color: 0x2f6f86, shininess: 160, specular: 0xdff2ff, transparent: true, opacity: .9, alphaMap: new T.CanvasTexture(mc), depthWrite: false, normalMap: wnm, normalScale: new T.Vector2(.5, .5)}));
    if (panorama) {
      // Match SphereGeometry UVs, with a separate wind ripple scale at grazing angles.
      water.material.onBeforeCompile = shader => {
        shader.uniforms.hullCenter = {value:hull};
        shader.uniforms.skyPhoto = {value:panorama};
        shader.fragmentShader = 'uniform sampler2D skyPhoto; uniform vec3 hullCenter;\n' + shader.fragmentShader.replace('#include <opaque_fragment>', `
          vec3 eye = normalize(vViewPosition);
          vec3 worldEye = inverseTransformDirection(eye,viewMatrix);
          vec3 wave = inverseTransformDirection(normal,viewMatrix);
          vec2 chop = texture2D(normalMap,mat2(.49,.31,-.31,.49)*vNormalMapUv.yx+normal.xz*.09).rg-.5;
          vec3 up = normalize(vec3(wave.x*.55+chop.x*.16,1.,wave.z*.55+chop.y*.16));
          vec3 reflected = reflect(-worldEye,up);
          float skyU = atan(reflected.z,-reflected.x)/6.2831853+.5;
          float skyV = .5+asin(clamp(abs(reflected.y),0.,1.))/3.14159265;
          vec3 cloud = texture2D(skyPhoto,vec2(fract(skyU+.5),skyV)).rgb;
          float fresnel = .035+.79*pow(1.-clamp(dot(up,worldEye),0.,1.),4.);
          outgoingLight = mix(vec3(.024,.089,.082),cloud*.66,fresnel);
          vec2 delta = cameraPosition.xz - worldEye.xz*length(vViewPosition) - hullCenter.xz;
          vec2 axis = vec2(sin(hullCenter.y),cos(hullCenter.y));
          float keel = length(vec2(dot(delta,axis)/14.,dot(delta,vec2(axis.y,-axis.x))/5.));
          outgoingLight *= .32+.68*smoothstep(.42,1.16,keel);
          #include <opaque_fragment>`);
      };
      water.material.opacity = .98;
    }
    scene.add(water);

    // vegetation: read the imagery for canopy / grass / bare ground, then plant the kinds of trees recorded here
    const cover = (x, z) => { if (!sd || !satOK) return Math.random() < .5 ? 2 : 1; const X = Math.round((x/size+.5)*(SS-1)), Y = Math.round((z/size+.5)*(SS-1)), p = (Y*SS+X)*4, r = sd[p], g = sd[p+1], b = sd[p+2];
      if (!(g >= r * .95 && g > b)) return 0; return (r + g + b) / 3 < 105 ? 2 : 1; };
    gmsg('Working out which trees grow here…');
    let flora = {trees: [], shrubs: []};
    try { flora = await floraFor(lat, lng); } catch (e) {}
    if (token !== G.token) return;
    const tropical = Math.abs(lat) < 23.5, known = flora.trees.length > 0;
    if (composition.trees > 0 && !known) { const f = tropical ? 'tropical' : Math.abs(lat) > 52 ? 'conifer' : 'round'; flora.trees = [{it: null, form: f, w: 5, color: new T.Color(FORM_COLOR[f])}]; if (tropical) flora.trees.push({it: null, form: 'palm', w: 1, color: new T.Color(FORM_COLOR.palm)}); }
    if (composition.shrubs > 0 && !flora.shrubs.length) flora.shrubs = [{it: null, form: 'shrub', w: 1, color: new T.Color(FORM_COLOR.shrub)}];
    if (!(composition.trees > 0)) flora.trees = [];
    if (!(composition.shrubs > 0)) flora.shrubs = [];
    const wpick = (list, u) => { let tot = 0; for (const s of list) tot += s.w; let a = u * tot; for (const s of list) { a -= s.w; if (a <= 0) return s; } return list[list.length - 1]; };
    const frac = v => v - Math.floor(v), plants = {};
    for (let k = 0, made = 0; k < 16000 && made < 1900; k++) {
      const a = Math.random() * 6.283, r = 5 + Math.sqrt(Math.random()) * 520, x = start.x + Math.cos(a) * r, z = start.z + Math.sin(a) * r;
      if (Math.abs(x) > lim0 || Math.abs(z) > lim0 || wet(x, z)) continue;
      const cv2 = cover(x, z), u = Math.random(); let sp = null;
      if (flora.trees.length && composition.trees > 0 && (cv2 === 2 || (cv2 === 1 && u < .05)) && Math.random() < composition.trees) { const cell = frac(Math.sin(Math.floor(x/45) * 127.1 + Math.floor(z/45) * 311.7) * 43758.5453); sp = wpick(flora.trees, Math.random() < .65 ? cell : Math.random()); }
      else if (flora.shrubs.length && composition.shrubs > 0 && cv2 === 1 && u < .16 && Math.random() < composition.shrubs) sp = wpick(flora.shrubs, Math.random());
      if (!sp) continue;
      (plants[sp.form] = plants[sp.form] || []).push([x, z, sp]); made++;
    }
    const forms = treeForms(), ltex = leafTexture(), ntex = needleTexture(), ptex = palmFrondTexture(), btex = barkImage ? photo(barkImage) : barkTexture(), crowns = [], bySp = new Map();
    if (barkImage) btex.repeat.set(1, 5);
    for (const f in plants) for (const e of plants[f]) { if (!bySp.has(e[2])) bySp.set(e[2], []); bySp.get(e[2]).push(e); }
    let photoKinds = 0;
    for (const [sp, list] of bySp) {
      const F = forms[sp.form], n = list.length, it = sp.it;
      const trunk = new T.InstancedMesh(F.trunk, new T.MeshLambertMaterial({color: barkImage ? 0xc7b8a6 : F.bark, map: btex}), n);
      const crownMap = F.two ? ptex : F.needles ? ntex : ltex;
      const core = new T.InstancedMesh(F.crown, F.two
        ? new T.MeshLambertMaterial({color: sp.color.clone().multiplyScalar(1.15), map: crownMap, alphaTest: .28, side: T.DoubleSide, emissive: sp.color.clone().multiplyScalar(.32), emissiveIntensity: .9})
        : new T.MeshLambertMaterial({color: sp.color.clone().multiplyScalar(F.cards ? .55 : 1.15), map: crownMap, emissive: sp.color.clone().multiplyScalar(.12), emissiveIntensity: .45}), n);
      let cards = null;
      if (F.cards) { const tex = leafCluster(sp.img, sp.color); if (tex.userData.real) photoKinds++; cards = new T.InstancedMesh(F.cards, new T.MeshLambertMaterial({map: tex, alphaTest: .28, side: T.DoubleSide, emissive: 0x1c3414, emissiveIntensity: .55}), n); }
      const m4 = new T.Matrix4(), q = new T.Quaternion(), up = new T.Vector3(0, 1, 0), col = new T.Color();
      list.forEach(([x, z], i) => {
        const h = F.h[0] + Math.random() * (F.h[1] - F.h[0]), w = h * (.85 + Math.random() * .4);
        q.setFromAxisAngle(up, Math.random() * 6.283); m4.compose(new T.Vector3(x, hAt(x, z) - .3, z), q, new T.Vector3(w, h, w));
        cast(x-h*.33,z-h*.21,Math.max(1,w*.54),.68);
        cast(x,z,Math.max(1,w*.17),.83);
        trunk.setMatrixAt(i, m4); core.setMatrixAt(i, m4);
        if (cards) { cards.setMatrixAt(i, m4); const v = .82 + Math.random() * .28; cards.setColorAt(i, col.setRGB(v, v, v)); }
      });
      for (const o of [trunk, core, cards]) if (o) { o.userData.it = it; scene.add(o); crowns.push(o); }
    }
    // grass underfoot, coloured from the satellite pixel beneath it
    const gt = []; if (composition.grass > 0) for (let k = 0; k < 30000 && gt.length < 9000 * composition.grass; k++) { const a = Math.random()*6.283, r = Math.sqrt(Math.random())*120, x = start.x + Math.cos(a)*r, z = start.z + Math.sin(a)*r; if (!wet(x, z) && !wet(x+mpp,z) && !wet(x-mpp,z) && !wet(x,z+mpp) && !wet(x,z-mpp) && cover(x, z) > 0) gt.push([x, z]); }
    if (gt.length) {
      const q1 = new T.PlaneGeometry(.7, .5); q1.translate(0, .25, 0); const q2 = q1.clone(); q2.rotateY(1.57); const gg = gmerge([q1, q2]), gn = gg.attributes.normal; for (let i = 0; i < gn.count; i++) gn.setXYZ(i, 0, 1, 0);
      const grass = new T.InstancedMesh(gg, new T.MeshBasicMaterial({map: grassTexture(), alphaTest: .4, side: T.DoubleSide}), gt.length);
      const m4 = new T.Matrix4(), q = new T.Quaternion(), up = new T.Vector3(0, 1, 0), col = new T.Color();
      gt.forEach(([x, z], i) => { const sc = .18 + Math.random()**2*.64; q.setFromAxisAngle(up, Math.random()*3.14); m4.compose(new T.Vector3(x, hAt(x, z) - .03, z), q, new T.Vector3(sc, sc*(.7 + Math.random()*.9), sc)); grass.setMatrixAt(i, m4);
        if (sd && satOK) { const X = Math.round((x/size+.5)*(SS-1)), Y = Math.round((z/size+.5)*(SS-1)), p = (Y*SS+X)*4; col.setRGB(sd[p]/255, sd[p+1]/255, sd[p+2]/255, T.SRGBColorSpace).multiplyScalar(1.15 + Math.random() * .3); } else col.set(0x6f9a4a);
        grass.setColorAt(i, col.lerp(new T.Color(0x829546),.57)); });
      scene.add(grass);
    }
    const treeIds = new Set(flora.trees.concat(flora.shrubs).filter(s => s.it).map(s => s.it.taxon.id));
    const names = flora.trees.filter(s => s.it).slice(0, 4).map(s => s.it.taxon.preferred_common_name || s.it.taxon.name);
    $('ghelp').textContent = 'Drag to look around · W A S D or arrow keys to walk · Shift to run · Space or Jump to hop · F or Pick up for grass or rock · E to look at something nearby · tap a tree, plant or animal · Build to place blocks · Homestead for a house, garden, or well · tap the clock to skip time' +
      (known && photoKinds ? ` · ${photoKinds} kinds wear leaves from real photos` : '') +
      (composition.vegetation === 'none' ? ` · Ground here is ${composition.label}` : known ? ` · Trees here come from local records: ${names.join(', ')}${flora.trees.length > 4 ? ' and ' + (flora.trees.length - 4) + ' more' : ''}` : ' · No tree records here, so the trees are generic for this climate');

    // player
    const P = {x: start.x, z: start.z, yaw, pitch: -.05}, keys = {}; let walk = false, drag = null, moved = 0;
    const lim = size / 2 - 40;
    const kd = e => { keys[e.code] = true; if (/^Arrow/.test(e.code) || e.code === 'Space') e.preventDefault(); if (e.code === 'Escape') exitGround(); if (e.code === 'Space' && window.groundMove) groundMove.jump(); if (e.code === 'KeyE' && window.groundNear) showItem(window.groundNear.it); if (e.code === 'KeyF' && window.groundPickup) { const bit = groundPickup.nearest(P); if (bit) groundPickup.openMacro(bit); } if (window.groundBuild && window.groundBuild.on && /^Digit[1-4]$/.test(e.code)) groundBuild.select(+e.code.slice(5) - 1); if (e.code === 'KeyQ' && window.groundBuild) groundBuild.breakAimed(); if (e.code === 'KeyB') { if (window.groundBuild) groundBuild.setBuild(!groundBuild.on); } }, ku = e => { keys[e.code] = false; };
    addEventListener('keydown', kd); addEventListener('keyup', ku);
    cv.onpointerdown = e => { drag = [e.clientX, e.clientY]; moved = 0; cv.setPointerCapture(e.pointerId); };
    cv.onpointermove = e => { if (!drag) return; const dx = e.clientX - drag[0], dy = e.clientY - drag[1]; moved += Math.abs(dx) + Math.abs(dy); drag = [e.clientX, e.clientY]; P.yaw -= dx * .004; P.pitch = Math.max(-1.2, Math.min(1.2, P.pitch - dy * .004)); };
    cv.onpointerup = e => { drag = null; if (moved >= 6) return; if (window.groundHomestead && groundHomestead.pending) { groundHomestead.placeAimed(); return; } if (window.groundBuild && groundBuild.on) { groundBuild.use(); return; } if (!pick(e.clientX, e.clientY) && !takePickup(e.clientX, e.clientY) && window.groundMove) groundMove.jump(); };
    const wb = $('gwalk'); wb.onpointerdown = e => { walk = true; e.preventDefault(); }; wb.onpointerup = wb.onpointerleave = wb.onpointercancel = () => { walk = false; };

    const day = typeof createDayCycle === 'function' ? createDayCycle({T, scene, dome, sun, hemi, sky, fog: scene.fog, panorama, root: $('ground'), exposure: v => { ren.toneMappingExposure = v; }}) : null;
    window.groundDay = day;
    let build = null, homestead = null;
    const mover = typeof createGroundMove === 'function' ? createGroundMove({T, scene, hAt, wet, lim, composition, P, start, extraObstacles: () => (build ? build.obstacles : []).concat(homestead ? homestead.obstacles : [])}) : null;
    window.groundMove = mover;
    const jb = $('gjump'); if (jb) jb.onclick = () => mover && mover.jump();
    const pickup = typeof createGroundPickup === 'function' ? createGroundPickup({T, scene, hAt, wet, lim, composition, start}) : null;
    window.groundPickup = pickup;
    const pb = $('gpick'); if (pb) pb.onclick = () => { const bit = pickup && pickup.nearest(P); if (bit) pickup.openMacro(bit); };
    build = typeof createGroundBuild === 'function' ? createGroundBuild({T, scene, cam, canvas: cv, hAt, wet, lim, composition, P, ground: groundMesh, root: $('ground'), feet: () => (mover ? mover.update(0) - 1.7 : hAt(P.x, P.z))}) : null;
    window.groundBuild = build;
    homestead = typeof createGroundHomestead === 'function' ? createGroundHomestead({T, scene, cam, canvas: cv, hAt, wet, lim, composition, flora, lat, ground: groundMesh, root: $('ground'), say: gmsg}) : null;
    window.groundHomestead = homestead;
    const boat = sailing(scene, P, wet, hAt, lim, keys, wb);
    const clearShore = shore && Math.abs(lat+6.7)<.01 && Math.abs(lng+76.222)<.01
      ? shoreLife(scene,P,hAt,wet,token,crowns) : null;
    // wildlife
    const critters = [], ray = new T.Raycaster();
    const KIND = { // [how many, size m, height above ground, behaviour]
      Aves:[12,1.3,[2.5,10],'fly'], Mammalia:[5,1.7,[.9,.9],'roam'], Reptilia:[4,.8,[.45,.45],'roam'], Amphibia:[4,.5,[.3,.3],'still'],
      Insecta:[10,.45,[.8,2.2],'buzz'], Arachnida:[3,.4,[.4,1.2],'still'], Plantae:[14,1.6,[.85,.85],'still'], Fungi:[3,.5,[.3,.3],'still'],
      Mollusca:[2,.4,[.25,.25],'still'], Actinopterygii:[8,.9,[.15,.15],'swim']
    };
    function drawGrowingPlant(x, tint) {
      const g = tint || [62, 110, 48];
      x.clearRect(0, 0, 256, 256);
      x.strokeStyle = `rgb(${g[0] * 0.55 | 0},${g[1] * 0.6 | 0},${g[2] * 0.45 | 0})`;
      x.lineWidth = 10; x.lineCap = 'round';
      x.beginPath(); x.moveTo(128, 252); x.quadraticCurveTo(116, 160, 132, 36); x.stroke();
      for (let i = 0; i < 11; i++) {
        const y = 228 - i * 17, side = i % 2 ? 1 : -1, len = 48 + (i % 3) * 12;
        x.fillStyle = `rgb(${Math.min(255, g[0] + i * 4)},${Math.min(255, g[1] + 8)},${g[2]})`;
        x.beginPath();
        x.moveTo(128, y);
        x.quadraticCurveTo(128 + side * len * 0.6, y - 16, 128 + side * len, y - 4);
        x.quadraticCurveTo(128 + side * len * 0.45, y + 10, 128, y + 6);
        x.fill();
      }
    }
    function photoTint(im, fallback) {
      if (!im) return fallback;
      try {
        const c = document.createElement('canvas'); c.width = c.height = 24;
        const x = c.getContext('2d', {willReadFrequently: true});
        x.drawImage(im, 0, 0, 24, 24);
        const d = x.getImageData(0, 0, 24, 24).data; let r = 0, g = 0, b = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
        return [r / n, g / n, b / n];
      } catch (e) { return fallback; }
    }
    function drawCreature(x, kind, tint) {
      const src = tint || [70, 78, 62];
      const g = [Math.min(120, src[0] * 0.55 + 28), Math.min(130, src[1] * 0.55 + 32), Math.min(100, src[2] * 0.5 + 22)];
      const fill = `rgb(${g[0] | 0},${g[1] | 0},${g[2] | 0})`;
      const dark = `rgb(${g[0] * 0.55 | 0},${g[1] * 0.55 | 0},${g[2] * 0.55 | 0})`;
      x.clearRect(0, 0, 256, 256);
      x.fillStyle = fill;
      if (kind === 'Aves') {
        x.beginPath(); x.ellipse(112, 148, 62, 30, -0.15, 0, 6.283); x.fill();
        x.beginPath(); x.ellipse(168, 124, 22, 18, 0, 0, 6.283); x.fill();
        x.fillStyle = dark; x.beginPath(); x.moveTo(58, 150); x.lineTo(12, 118); x.lineTo(70, 168); x.fill();
        x.beginPath(); x.moveTo(96, 138); x.quadraticCurveTo(118, 62, 196, 96); x.quadraticCurveTo(140, 118, 100, 156); x.fill();
      } else if (kind === 'Actinopterygii') {
        x.beginPath(); x.ellipse(124, 150, 58, 22, 0, 0, 6.283); x.fill();
        x.fillStyle = dark; x.beginPath(); x.moveTo(176, 150); x.lineTo(214, 128); x.lineTo(214, 172); x.fill();
      } else if (kind === 'Insecta' || kind === 'Arachnida') {
        x.beginPath(); x.ellipse(128, 150, 28, 16, 0, 0, 6.283); x.fill();
        x.strokeStyle = dark; x.lineWidth = 3;
        for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(128, 150); x.lineTo(128 + s * (28 + i * 8), 132 + i * 16); x.stroke(); }
      } else {
        x.beginPath(); x.ellipse(120, 168, 52, 26, 0, 0, 6.283); x.fill();
        x.beginPath(); x.ellipse(168, 146, 20, 16, 0, 0, 6.283); x.fill();
        x.fillStyle = dark;
        x.fillRect(92, 186, 8, 28); x.fillRect(140, 186, 8, 28);
      }
    }
    function cutoutTexture(t, im) {
      const S = 256, c = document.createElement('canvas'); c.width = c.height = S;
      const x = c.getContext('2d', {willReadFrequently: true});
      const kind = t.iconic_taxon_name || '';
      const plant = kind === 'Plantae' || kind === 'Fungi';
      const tint = photoTint(im, plant ? [62, 110, 48] : [78, 74, 64]);
      if (plant) drawGrowingPlant(x, [Math.min(150, tint[0] * 0.7 + 30), Math.min(180, tint[1] * 0.75 + 40), Math.min(100, tint[2] * 0.6 + 16)]);
      else drawCreature(x, kind, tint);
      const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace; return tex;
    }
    function mountSprite(sp, mode) {
      const grounded = mode !== 'fly' && mode !== 'buzz';
      sp.center.set(0.5, grounded ? 0 : 0.5);
      sp.material.transparent = true;
      sp.material.alphaTest = 0.18;
      sp.material.depthWrite = false;
    }
    function place(kind, needWet) {
      for (let k = 0; k < 60; k++) { const a = P.yaw + Math.PI + (Math.random() - .5) * 2.6, r = 8 + Math.random() * (needWet ? 140 : 90), x = P.x - Math.sin(a) * -r, z = P.z - Math.cos(a) * -r;
        if (Math.abs(x) < lim && Math.abs(z) < lim && wet(x, z) === needWet) return [x, z]; }
      return null;
    }
    async function populateReal() {
      const r = await fetch(`https://api.inaturalist.org/v1/observations?lat=${lat.toFixed(4)}&lng=${lng.toFixed(4)}&radius=3&photos=true&geo=true&quality_grade=research&per_page=200&order_by=votes&locale=en`);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const res = (await r.json()).results || []; if (token !== G.token) return 0;
      const cand = [];
      for (const o of res) { const t = o.taxon || {}, K = KIND[t.iconic_taxon_name], g = o.geojson && o.geojson.coordinates; if (!K || !g || o.obscured || treeIds.has(t.id)) continue;
        const ph = (o.photos || []).find(p => /inaturalist-open-data/.test(p.url || '')); if (!ph) continue;
        const ox = ((g[0] + 180) / 360 * n - tx) * 256, oy = ((1 - Math.asinh(Math.tan(g[1] * Math.PI / 180)) / Math.PI) / 2 * n - ty) * 256;
        const x = (ox/(S-1) - .5) * size, z = (oy/(S-1) - .5) * size; if (Math.abs(x) > lim || Math.abs(z) > lim) continue;
        cand.push({o, t, K, x, z, u: ph.url.replace('/square.', '/medium.'), d: Math.hypot(x - P.x, z - P.z)}); }
      cand.sort((a, b) => a.d - b.d); const per = {}; let made = 0;
      for (const c of cand) { if (made >= 140) break; per[c.t.id] = (per[c.t.id] || 0) + 1; if (per[c.t.id] > 3) continue;
        let w = wet(c.x, c.z); let mode = c.K[3]; if (mode === 'swim' && !w) mode = 'still';
        if (w && mode !== 'swim' && mode !== 'fly' && mode !== 'buzz') {
          const dry = place(c.t.iconic_taxon_name, false); if (dry) { c.x = dry[0]; c.z = dry[1]; w = false; }
          mode = 'still';
        }
        const sp = new T.Sprite(new T.SpriteMaterial({map: cutoutTexture(c.t, null), fog: true}));
        mountSprite(sp, mode);
        const grounded = mode !== 'fly' && mode !== 'buzz';
        const cr = {sp, it: {taxon: c.t, obs: c.o}, mode, hx: c.x, hz: c.z, lift: grounded ? 0 : c.K[2][0] + Math.random() * (c.K[2][1] - c.K[2][0]), ph: Math.random() * 6.283, r: mode === 'fly' ? 3 + Math.random() * 4 : 1 + Math.random(), sz: c.K[1]};
        sp.scale.set(c.K[1] * 1.15, c.K[1] * (c.t.iconic_taxon_name === 'Plantae' || c.t.iconic_taxon_name === 'Fungi' ? 1.8 : 1.25), 1); sp.userData = cr; scene.add(sp); critters.push(cr); made++;
        if (grounded && typeof contactShadowMesh === 'function') { cr.shadow = contactShadowMesh(T, c.K[1] * 0.45); scene.add(cr.shadow); }
        gimg(c.u).then(im => { if (token === G.token) { sp.material.map = cutoutTexture(c.t, im); sp.material.needsUpdate = true; } }).catch(() => {});
      }
      return made;
    }
    async function populate() {
      const base = `https://api.inaturalist.org/v1/observations/species_counts?lat=${lat.toFixed(4)}&lng=${lng.toFixed(4)}&quality_grade=research&locale=en`;
      const get = async q => { const r = await fetch(base + q); if (!r.ok) throw new Error('HTTP ' + r.status); return (await r.json()).results || []; };
      let all = [];
      for (const km of [15, 60]) { const [a, f] = await Promise.all([get(`&radius=${km}&per_page=120`), get(`&radius=${km}&per_page=12&iconic_taxa=Actinopterygii`)]); all = a.concat(f); if (a.length > 15) break; }
      if (token !== G.token) return;
      const seen = new Set(), count = {}, shown = []; let made = 0;
      for (const it of all) {
        const t = it.taxon || {}, K = KIND[t.iconic_taxon_name]; if (!K || seen.has(t.id) || treeIds.has(t.id)) continue; seen.add(t.id);
        count[t.iconic_taxon_name] = (count[t.iconic_taxon_name] || 0) + 1; if (count[t.iconic_taxon_name] > K[0]) continue;
        const xy = place(t.iconic_taxon_name, K[3] === 'swim'); if (!xy) continue;
        const sp = new T.Sprite(new T.SpriteMaterial({map: cutoutTexture(t, null), fog: true}));
        mountSprite(sp, K[3]);
        const grounded = K[3] !== 'fly' && K[3] !== 'buzz';
        const c = {sp, it, mode: K[3], hx: xy[0], hz: xy[1], lift: grounded ? 0 : K[2][0] + Math.random() * (K[2][1] - K[2][0]), ph: Math.random() * 6.283, r: K[3] === 'fly' ? 4 + Math.random() * 10 : 1 + Math.random() * 3, sz: K[1]};
        sp.scale.set(K[1] * 1.15, K[1] * (t.iconic_taxon_name === 'Plantae' || t.iconic_taxon_name === 'Fungi' ? 1.8 : 1.25), 1); sp.userData = c; scene.add(sp); critters.push(c); made++;
        if (grounded && typeof contactShadowMesh === 'function') { c.shadow = contactShadowMesh(T, K[1] * 0.45); scene.add(c.shadow); }
        shown.push([t, sp]);
      }
      openPhotos(shown.map(e => e[0])).then(urls => shown.forEach(([t, sp]) => { const u = urls[t.id]; if (u) gimg(u).then(im => { if (token === G.token) { sp.material.map = cutoutTexture(t, im); sp.material.needsUpdate = true; } }).catch(() => {}); }));
      gmsg(made ? '' : 'No recorded wildlife near here yet, so the scene is empty of animals.');
    }
    if (composition.wildlife === false) gmsg('Ground here is ' + composition.label + '.');
    else populateReal().then(k => { if (token !== G.token) return; if (k >= 8) { gmsg(''); G.dbg.real = k; return; } return populate(); })
      .catch(() => populate()).catch(() => gmsg('Could not reach the species database, so no wildlife is shown. The terrain is real.'));

    const itemOf = hit => hit.object.userData.it;
    function takePickup(cx, cy) {
      if (!pickup) return false;
      const r = cv.getBoundingClientRect(); ray.setFromCamera(new T.Vector2((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1), cam);
      ray.far = 8; const hit = ray.intersectObjects(pickup.items.filter(m => m.visible))[0];
      if (!hit) return false;
      pickup.openMacro(hit.object); return true;
    }
    function pick(cx, cy) {
      const r = cv.getBoundingClientRect(); ray.setFromCamera(new T.Vector2((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1), cam);
      ray.far = 160; const hit = ray.intersectObjects(critters.map(c => c.sp).concat(crowns))[0], it = hit && itemOf(hit); if (!it) { $('gcard').hidden = true; return false; }
      const t = it.taxon || {}, d = $('gcard');
      const h = document.createElement('h2'); h.textContent = t.preferred_common_name || t.name || 'Unnamed';
      const s = document.createElement('div'); s.className = 's'; s.textContent = t.name || '';
      const k = document.createElement('div'); k.textContent = it.obs ? `Recorded nearby${it.obs.observed_on ? ' on ' + it.obs.observed_on : ''}${it.obs.user && it.obs.user.login ? ' by ' + it.obs.user.login : ''}` : `${it.count} verified ${it.count === 1 ? 'sighting' : 'sightings'} around here`;
      const x = document.createElement('button'); x.className = 'pill'; x.textContent = 'Close'; x.onclick = () => { d.hidden = true; };
      const kids = [h, s, k];
      if (it.reference) {
        k.textContent = "Laguna Azul photo · illustrative placement";
        const link = document.createElement("a");
        link.href = "https://www.inaturalist.org/observations/" + it.reference;
        link.textContent = "Original observation · CC0"; link.target = "_blank"; link.rel="noopener"; kids.push(link);
      }
      if (t.id) { const a = document.createElement('a'); a.href = 'https://www.inaturalist.org/taxa/' + encodeURIComponent(t.id); a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'More on iNaturalist'; kids.push(a); }
      kids.push(x); d.replaceChildren(...kids); d.hidden = false;
      return true;
    }
    function showItem(it) {
      if (!it) return false;
      const t = it.taxon || {}, d = $('gcard');
      const h = document.createElement('h2'); h.textContent = t.preferred_common_name || t.name || 'Unnamed';
      const s = document.createElement('div'); s.className = 's'; s.textContent = t.name || '';
      const k = document.createElement('div'); k.textContent = it.obs ? `Recorded nearby${it.obs.observed_on ? ' on ' + it.obs.observed_on : ''}` : 'Nearby';
      const x = document.createElement('button'); x.className = 'pill'; x.textContent = 'Close'; x.onclick = () => { d.hidden = true; };
      d.replaceChildren(h, s, k, x); d.hidden = false; return true;
    }

    const fit = () => { const w = cv.clientWidth, h = cv.clientHeight; ren.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); if (window.Realism) Realism.resize(); };
    addEventListener('resize', fit); fit();
    let last = performance.now(), raf = 0, tick = 0; const center = new T.Vector2(0, 0);
    if (window.Realism && Realism.enabled()) Realism.attach({T, ren, scene, cam, dome, panorama, gmat, water, wgeo, hull, hAt, wet, lat, lng, crowns, critters, stex, btex, ltex});
    function frame(now) {
      raf = requestAnimationFrame(frame);
      const dt = Math.min(.05, (now - last) / 1000), t = now / 1000; last = now;
      let f = (keys.KeyW || keys.ArrowUp || walk ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0), s = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0);
      if (!boat.aboard && (f || s)) {
        const v = (keys.ShiftLeft || keys.ShiftRight ? 16 : 5) * dt, sn = Math.sin(P.yaw), cs = Math.cos(P.yaw);
        const nx = P.x + (-sn * f + cs * s) * v, nz = P.z + (-cs * f - sn * s) * v;
        if (mover) mover.tryMove(nx, nz);
        else if (Math.abs(nx) < lim && Math.abs(nz) < lim && !wet(nx, nz)) { P.x = nx; P.z = nz; }
      }
      const eye = mover ? mover.update(dt) : hAt(P.x, P.z) + 1.7;
      cam.position.set(P.x, eye, P.z); cam.rotation.set(P.pitch, P.yaw, 0, 'YXZ');
      boat.frame(dt,t,f,s,cam);
      if (boat.ship.visible) hull.set(boat.ship.position.x,boat.ship.rotation.y,boat.ship.position.z);
      else hull.x=1e6;
      water.position.y = Math.sin(t * .8) * .04; wnm.offset.set(t * .012, t * .007); dome.position.copy(cam.position);
      if (day) day.frame(dt, cam);
      if (build) build.frame();
      if (homestead) homestead.frame();
      for (const c of critters) {
        const dx = c.hx - P.x, dz = c.hz - P.z, d = Math.hypot(dx, dz);
        if ((c.mode === 'fly' || c.mode === 'roam') && d < 6 && !c.flee) { // startled: move off
          const a = Math.atan2(dz, dx) + (Math.random() - .5), tx2 = c.hx + Math.cos(a) * 28, tz2 = c.hz + Math.sin(a) * 28;
          if (Math.abs(tx2) < lim && Math.abs(tz2) < lim && !wet(tx2, tz2)) c.flee = [tx2, tz2];
        }
        if (c.flee) { const ex = c.flee[0] - c.hx, ez = c.flee[1] - c.hz, e = Math.hypot(ex, ez), st = 14 * dt; if (e < st) c.flee = null; else { c.hx += ex / e * st; c.hz += ez / e * st; } }
        let x = c.hx, z = c.hz, y = c.lift;
        if (c.mode === 'fly') { x += Math.cos(t * .5 + c.ph) * c.r; z += Math.sin(t * .5 + c.ph) * c.r; y += Math.sin(t * 1.3 + c.ph) * .8; }
        else if (c.mode === 'buzz') { x += Math.sin(t * 2.3 + c.ph) * .8; z += Math.cos(t * 1.9 + c.ph) * .8; y += Math.sin(t * 5 + c.ph) * .15; }
        else if (c.mode === 'roam') { x += Math.cos(t * .12 + c.ph) * c.r; z += Math.sin(t * .12 + c.ph) * c.r; }
        else if (c.mode === 'swim') { x += Math.cos(t * .3 + c.ph) * c.r; z += Math.sin(t * .3 + c.ph) * c.r; y += Math.sin(t * 2 + c.ph) * .08; if (!wet(x, z)) { x = c.hx; z = c.hz; } }
        const grounded = c.mode !== 'fly' && c.mode !== 'buzz';
        const swimY = c.mode === 'swim' ? 0.28 : 0.02;
        c.sp.position.set(x, hAt(x, z) + (grounded ? swimY : y + c.sz * .1), z);
        if (c.shadow) c.shadow.position.set(x - 0.06, hAt(x, z) + (wet(x, z) ? 0.34 : 0.04), z + 0.04);
        if (sd && satOK && c.sp.material) {
          const X = Math.max(0, Math.min(SS - 1, Math.round((x / size + .5) * (SS - 1))));
          const Y = Math.max(0, Math.min(SS - 1, Math.round((z / size + .5) * (SS - 1))));
          const p = (Y * SS + X) * 4, lum = (sd[p] + sd[p + 1] + sd[p + 2]) / 3;
          const lift = Math.max(0.86, Math.min(1.06, 0.78 + lum / 420));
          c.sp.material.color.setRGB(lift, lift * (sd[p + 1] > sd[p] ? 1.01 : 0.99), lift * 0.98);
        }
      }
      if (++tick % 8 === 0) { ray.far = 70; ray.setFromCamera(center, cam); const hit = ray.intersectObjects(critters.map(c => c.sp).concat(crowns))[0], it = hit && itemOf(hit), tag = $('gtag');
        const near = mover ? mover.nearby(critters, crowns) : null; window.groundNear = near;
        if (it) { const tx3 = it.taxon || {}; tag.textContent = (tx3.preferred_common_name || tx3.name || '') + ' · tap it to learn more'; tag.hidden = false; }
        else if (near) { const tx3 = near.it.taxon || {}; tag.textContent = (tx3.preferred_common_name || tx3.name || 'Nearby') + ' · press E or tap to look'; tag.hidden = false; }
        else if (pickup && pickup.nearest(P)) { tag.textContent = 'A ' + pickup.kind.label + ' is at your feet · press F or Pick up'; tag.hidden = false; }
        else tag.hidden = true; }
      const realismDrew = window.Realism && Realism.frame(t, dt, cam, hull);
      if (day) day.apply(cam);
      if (!realismDrew) ren.render(scene, cam);
    }
    raf = requestAnimationFrame(frame);
    G.stop = () => { if (window.Realism) Realism.dispose(); mover?.dispose(); pickup?.dispose(); build?.dispose(); homestead?.dispose(); day?.dispose(); window.groundMove = null; window.groundNear = null; window.groundPickup = null; window.groundBuild = null; window.groundHomestead = null; window.groundDay = null; clearShore?.(); boat.dispose(); panorama?.dispose(); canopy.dispose(); dtex.dispose(); btex.dispose(); cancelAnimationFrame(raf); removeEventListener('keydown', kd); removeEventListener('keyup', ku); removeEventListener('resize', fit); ren.dispose(); };
    G.dbg = {P, boat, critters, shore: !!shore, trees: Object.fromEntries(Object.entries(plants).map(([k, v]) => [k, v.length])), known, composition, day, build, homestead};
    gmsg(shore ? 'You are standing at the water\u2019s edge. Looking for the local wildlife…' : 'Looking for the local wildlife…');
  } catch (e) {
    if (token !== G.token) return;
    gmsg('Could not build this spot: the elevation data did not load. Go back and try again, or try another place.');
  }
}
function exitGround() { if (G.stop) G.stop(); G.stop = null; G.run = false; G.token = null; $('ground').hidden = true; }
$('gexit').onclick = exitGround;
$('b-stand').onclick = () => { if (map.getZoom() < 10) { $('where').textContent = 'Zoom in closer first, then press Stand here'; return; } const c = map.getCenter(); enterGround(c.lat, c.lng); };
for (const [name, lat, lng] of [['Laguna Azul, Peru', -6.700, -76.222], ['Lake Naivasha, Kenya', -0.752, 36.418], ['Yellowstone Lake, USA', 44.537, -110.403]]) {
  const b = document.createElement('button'); b.className = 'pill'; b.textContent = name; b.onclick = () => (window.standAt || enterGround)(lat, lng); $('gplaces').append(b);
}
