// Opt-in terrain chunk streamer. Classic script, Three.js r160.
// Matches enterGround conventions: Y-up metres, Terrarium decode
//   H = R*256 + G + B/256 - 32768
// tile URL https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png
// satellite https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}

const CHUNK_SIZE = 384;
const LOD_RINGS = [96, 48, 16];
const TERRARIUM_Z = 14;

function decodeTerrarium(r, g, b) {
  return r * 256 + g + b / 256 - 32768;
}

function computeHeightNormals(geometry, hAt, eps) {
  const pos = geometry.attributes.position;
  const nrm = geometry.attributes.normal || null;
  const e = eps || 1.25;
  const normals = nrm ? nrm.array : new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    const hx = (hAt(x + e, z) - hAt(x - e, z)) / (2 * e);
    const hz = (hAt(x, z + e) - hAt(x, z - e)) / (2 * e);
    const inv = 1 / Math.hypot(hx, 1, hz);
    normals[i * 3] = -hx * inv;
    normals[i * 3 + 1] = inv;
    normals[i * 3 + 2] = -hz * inv;
  }
  if (nrm) nrm.needsUpdate = true;
  else geometry.setAttribute('normal', new (window.THREE.BufferAttribute)(normals, 3));
  return geometry;
}

function addSkirtGeometry(geometry, drop) {
  const T = window.THREE;
  const pos = geometry.attributes.position;
  const uv = geometry.attributes.uv;
  const idx = geometry.index ? Array.from(geometry.index.array) : null;
  const n = pos.count;
  // PlaneGeometry after rotateX(-PI/2): edges are min/max x and z.
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  for (let i = 0; i < n; i++) {
    minX = Math.min(minX, pos.getX(i)); maxX = Math.max(maxX, pos.getX(i));
    minZ = Math.min(minZ, pos.getZ(i)); maxZ = Math.max(maxZ, pos.getZ(i));
  }
  const edge = [];
  for (let i = 0; i < n; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    if (Math.abs(x - minX) < 1e-3 || Math.abs(x - maxX) < 1e-3 || Math.abs(z - minZ) < 1e-3 || Math.abs(z - maxZ) < 1e-3) edge.push(i);
  }
  const extra = edge.length;
  const P = new Float32Array((n + extra) * 3);
  const U = new Float32Array((n + extra) * 2);
  P.set(pos.array);
  if (uv) U.set(uv.array);
  const skirtDrop = drop == null ? 18 : drop;
  for (let k = 0; k < extra; k++) {
    const i = edge[k];
    P[(n + k) * 3] = pos.getX(i);
    P[(n + k) * 3 + 1] = pos.getY(i) - skirtDrop;
    P[(n + k) * 3 + 2] = pos.getZ(i);
    if (uv) { U[(n + k) * 2] = uv.getX(i); U[(n + k) * 2 + 1] = uv.getY(i); }
  }
  const out = new T.BufferGeometry();
  out.setAttribute('position', new T.BufferAttribute(P, 3));
  out.setAttribute('uv', new T.BufferAttribute(U, 2));
  const faces = [];
  if (idx) for (let i = 0; i < idx.length; i++) faces.push(idx[i]);
  else for (let i = 0; i < n; i++) faces.push(i);
  // Pair consecutive edge verts that share an edge and emit two triangles down the skirt.
  const key = (x, z) => x.toFixed(2) + ',' + z.toFixed(2);
  const byPos = new Map();
  edge.forEach((vi, k) => byPos.set(key(pos.getX(vi), pos.getZ(vi)), {vi, k}));
  function skirtQuad(a, b) {
    const A = byPos.get(key(pos.getX(a), pos.getZ(a)));
    const B = byPos.get(key(pos.getX(b), pos.getZ(b)));
    if (!A || !B) return;
    const a2 = n + A.k, b2 = n + B.k;
    faces.push(A.vi, B.vi, b2, A.vi, b2, a2);
  }
  // Walk unique edge samples along each side.
  const xs = [], zsN = [], zsS = [], xsW = [], xsE = [];
  for (let i = 0; i < n; i++) {
    if (Math.abs(pos.getZ(i) - minZ) < 1e-3) zsN.push(i);
    if (Math.abs(pos.getZ(i) - maxZ) < 1e-3) zsS.push(i);
    if (Math.abs(pos.getX(i) - minX) < 1e-3) xsW.push(i);
    if (Math.abs(pos.getX(i) - maxX) < 1e-3) xsE.push(i);
  }
  const byX = (a, b) => pos.getX(a) - pos.getX(b);
  const byZ = (a, b) => pos.getZ(a) - pos.getZ(b);
  zsN.sort(byX); zsS.sort(byX); xsW.sort(byZ); xsE.sort(byZ);
  for (let i = 0; i < zsN.length - 1; i++) skirtQuad(zsN[i], zsN[i + 1]);
  for (let i = 0; i < zsS.length - 1; i++) skirtQuad(zsS[i + 1], zsS[i]);
  for (let i = 0; i < xsW.length - 1; i++) skirtQuad(xsW[i + 1], xsW[i]);
  for (let i = 0; i < xsE.length - 1; i++) skirtQuad(xsE[i], xsE[i + 1]);
  out.setIndex(faces);
  out.computeVertexNormals();
  return out;
}

async function buildChunkInWorker(payload) {
  // Worker-ready stub: a later integration can post payload to a Worker.
  // Until then, build on the main thread with the same height function.
  if (payload && typeof payload.build === 'function') return payload.build(payload);
  return payload;
}

class TerrainLODStreamer {
  constructor(opts) {
    opts = opts || {};
    this.THREE = opts.THREE || window.THREE;
    this.scene = opts.scene;
    this.material = opts.material;
    this.hAt = opts.hAt;
    this.lat = opts.lat;
    this.lng = opts.lng;
    this.loadSatellite = opts.loadSatellite || null;
    this.cache = new Map();
    this.tileCache = new Map();
    this.chunks = new Map();
    this.hysteresis = opts.hysteresis || 48;
    this.viewRadius = opts.viewRadius || 3;
    this.group = new this.THREE.Group();
    this.group.name = 'terrainLOD';
    if (this.scene) this.scene.add(this.group);
  }

  chunkKey(cx, cz) { return cx + ',' + cz; }

  lodForDistance(dist, prevLod) {
    const rings = [CHUNK_SIZE * 0.75, CHUNK_SIZE * 1.8, CHUNK_SIZE * 3.4];
    let lod = 2;
    if (dist < rings[0]) lod = 0;
    else if (dist < rings[1]) lod = 1;
    if (prevLod == null) return lod;
    if (lod > prevLod && dist < rings[prevLod] + this.hysteresis) return prevLod;
    if (lod < prevLod && dist > rings[lod] - this.hysteresis) return prevLod;
    return lod;
  }

  async loadTerrariumTile(z, x, y) {
    const key = z + '/' + x + '/' + y;
    if (this.tileCache.has(key)) return this.tileCache.get(key);
    const url = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/' + z + '/' + x + '/' + y + '.png';
    const job = (async () => {
      const img = await new Promise((res, rej) => {
        const i = new Image();
        i.crossOrigin = 'anonymous';
        i.onload = () => res(i);
        i.onerror = () => rej(new Error('terrarium tile'));
        i.src = url;
      });
      const c = document.createElement('canvas');
      c.width = c.height = 256;
      const ctx = c.getContext('2d', {willReadFrequently: true});
      ctx.drawImage(img, 0, 0);
      const data = ctx.getImageData(0, 0, 256, 256).data;
      const H = new Float32Array(256 * 256);
      for (let p = 0; p < 256 * 256; p++) H[p] = decodeTerrarium(data[p * 4], data[p * 4 + 1], data[p * 4 + 2]);
      return H;
    })();
    this.tileCache.set(key, job);
    return job;
  }

  lngLatToTile(lng, lat, z) {
    const n = 2 ** z;
    const fx = (lng + 180) / 360 * n;
    const fy = (1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * n;
    return {fx, fy, n};
  }

  async sampleHeightGrid(cx, cz, segments) {
    const T = this.THREE;
    const size = CHUNK_SIZE;
    const originX = cx * size, originZ = cz * size;
    const geo = new T.PlaneGeometry(size, size, segments, segments);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    const hAt = this.hAt;
    if (typeof hAt === 'function') {
      for (let i = 0; i < pos.count; i++) {
        const x = originX + pos.getX(i), z = originZ + pos.getZ(i);
        pos.setY(i, hAt(x, z));
        pos.setX(i, x); pos.setZ(i, z);
      }
      computeHeightNormals(geo, (x, z) => hAt(x, z));
    } else if (this.lat != null) {
      const {fx, fy, n} = this.lngLatToTile(this.lng, this.lat, TERRARIUM_Z);
      const mpp = 40075016.686 * Math.cos(this.lat * Math.PI / 180) / n / 256;
      const tx = Math.floor(fx), ty = Math.floor(fy);
      const tile = await this.loadTerrariumTile(TERRARIUM_Z, tx, ty);
      for (let i = 0; i < pos.count; i++) {
        const x = originX + pos.getX(i), z = originZ + pos.getZ(i);
        const px = Math.max(0, Math.min(255, ((fx - tx) * 256 + x / mpp) | 0));
        const py = Math.max(0, Math.min(255, ((fy - ty) * 256 + z / mpp) | 0));
        pos.setY(i, tile[py * 256 + px]);
        pos.setX(i, x); pos.setZ(i, z);
      }
      const sample = (x, z) => {
        const px = Math.max(0, Math.min(255, ((fx - tx) * 256 + x / mpp) | 0));
        const py = Math.max(0, Math.min(255, ((fy - ty) * 256 + z / mpp) | 0));
        return tile[py * 256 + px];
      };
      computeHeightNormals(geo, sample);
    }
    return addSkirtGeometry(geo, 18);
  }

  async ensureChunk(cx, cz, lod) {
    const key = this.chunkKey(cx, cz);
    const prev = this.chunks.get(key);
    if (prev && prev.lod === lod) return prev;
    const segments = LOD_RINGS[lod] || LOD_RINGS[2];
    const built = await buildChunkInWorker({cx, cz, lod, segments, build: null});
    const geo = await this.sampleHeightGrid(cx, cz, segments);
    const mat = this.material || new this.THREE.MeshLambertMaterial({color: 0x4c6b3c});
    const mesh = new this.THREE.Mesh(geo, mat);
    mesh.receiveShadow = true;
    mesh.userData.chunk = {cx, cz, lod};
    if (this.loadSatellite) {
      try {
        const tex = await this.loadSatellite(cx, cz, CHUNK_SIZE);
        if (tex) {
          mesh.material = mat.clone();
          mesh.material.map = tex;
          mesh.material.needsUpdate = true;
        }
      } catch (e) {}
    }
    if (prev) {
      this.group.remove(prev.mesh);
      prev.mesh.geometry.dispose();
    }
    this.group.add(mesh);
    const rec = {mesh, lod, cx, cz, built};
    this.chunks.set(key, rec);
    return rec;
  }

  async update(camPos) {
    if (!camPos) return;
    const ccx = Math.round(camPos.x / CHUNK_SIZE);
    const ccz = Math.round(camPos.z / CHUNK_SIZE);
    const keep = new Set();
    const jobs = [];
    for (let z = ccz - this.viewRadius; z <= ccz + this.viewRadius; z++) {
      for (let x = ccx - this.viewRadius; x <= ccx + this.viewRadius; x++) {
        const dist = Math.hypot((x + 0.5) * CHUNK_SIZE - camPos.x, (z + 0.5) * CHUNK_SIZE - camPos.z);
        const prev = this.chunks.get(this.chunkKey(x, z));
        const lod = this.lodForDistance(dist, prev && prev.lod);
        keep.add(this.chunkKey(x, z));
        jobs.push(this.ensureChunk(x, z, lod));
      }
    }
    await Promise.all(jobs);
    for (const [key, rec] of this.chunks) {
      if (!keep.has(key)) {
        this.group.remove(rec.mesh);
        rec.mesh.geometry.dispose();
        this.chunks.delete(key);
      }
    }
  }

  dispose() {
    for (const rec of this.chunks.values()) {
      this.group.remove(rec.mesh);
      rec.mesh.geometry.dispose();
    }
    this.chunks.clear();
    if (this.scene) this.scene.remove(this.group);
  }
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {
    TerrainLODStreamer, CHUNK_SIZE, LOD_RINGS, decodeTerrarium, computeHeightNormals, addSkirtGeometry, buildChunkInWorker
  });
}
