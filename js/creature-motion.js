// Creature motion: turns one still wildlife cutout into a moving animal.
// A rig (assets/creature-rigs/*.json) names the parts of the cutout; a motion model moves them the way that kind of
// animal moves. Canvas 2D only, no dependencies, no build step. Defines one global: CreatureMotion.
// Owner: Claude (visuals and wildlife). Docs: docs/creature-motion.md. Demo: tests/creature-motion.html.
var CreatureMotion = (function () {
  'use strict';

  // ================================================================ maths
  const TAU = Math.PI * 2, DEG = Math.PI / 180;
  const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const lerp = (a, b, t) => a + (b - a) * t;
  const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const fract = v => v - Math.floor(v);
  const hash = n => fract(Math.sin(n * 127.1 + 311.7) * 43758.5453123);
  // Smooth value noise in [-1, 1].
  const noise = (x, seed) => { const i = Math.floor(x), f = x - i, s = seed * 17.13; return lerp(hash(i + s), hash(i + 1 + s), f * f * (3 - 2 * f)) * 2 - 1; };
  // Saccade: holds a random value in [-1, 1] and jumps to a new one `rate` times a second, each jump taking `dur` seconds.
  const sacc = (t, rate, seed, dur) => { const x = t * rate + hash(seed) * 9, i = Math.floor(x), u = smooth((x - i) / Math.max(1e-3, dur * rate)); return lerp(hash(i - 1 + seed * 7.7), hash(i + seed * 7.7), u) * 2 - 1; };
  // Occasional event: -1 most of the time, and 0..1 (progress) for `dur` seconds about once every `period` seconds.
  const event = (t, period, seed, dur) => { const x = t / period + hash(seed + 3) * 5, i = Math.floor(x), start = hash(i + seed * 3.3) * Math.max(0, 1 - dur / period), u = (x - i - start) * period / dur; return u > 0 && u < 1 ? u : -1; };
  const bump = u => u < 0 ? 0 : Math.sin(Math.PI * u);

  // Affine matrices as [a, b, c, d, e, f]: x' = a x + c y + e, y' = b x + d y + f (the canvas convention).
  const mul = (A, B, o) => {   // A after B
    const a = A[0] * B[0] + A[2] * B[1], b = A[1] * B[0] + A[3] * B[1], c = A[0] * B[2] + A[2] * B[3], d = A[1] * B[2] + A[3] * B[3];
    const e = A[0] * B[4] + A[2] * B[5] + A[4], f = A[1] * B[4] + A[3] * B[5] + A[5];
    o = o || []; o[0] = a; o[1] = b; o[2] = c; o[3] = d; o[4] = e; o[5] = f; return o;
  };
  const rotAbout = (ang, px, py) => { const c = Math.cos(ang), s = Math.sin(ang); return [c, s, -s, c, px - c * px + s * py, py - s * px - c * py]; };
  const wrap = a => { while (a > Math.PI) a -= TAU; while (a < -Math.PI) a += TAU; return a; };

  // ================================================================ registry and loading
  const RIGS = {}, MODELS = {}, IMAGES = {}, ASSETS = new Map();
  function define(rig) {
    if (Array.isArray(rig)) rig.forEach(define);
    else if (rig && rig.parts) RIGS[rig.id] = rig;
    else if (rig) for (const k in rig) { rig[k].id = rig[k].id || k; RIGS[k] = rig[k]; }
  }
  function loadImage(src, crossOrigin) {
    if (typeof src !== 'string') return src.complete && src.naturalWidth ? Promise.resolve(src) : new Promise((ok, no) => { src.addEventListener('load', () => ok(src)); src.addEventListener('error', () => no(Error('CreatureMotion: image failed to load'))); });
    return IMAGES[src] || (IMAGES[src] = new Promise((ok, no) => { const im = new Image(); if (crossOrigin) im.crossOrigin = crossOrigin; im.onload = () => ok(im); im.onerror = () => no(Error('CreatureMotion: could not load ' + src)); im.src = src; }));
  }
  function loadRig(rig) {
    if (!rig) return Promise.resolve(null);
    if (typeof rig === 'object') return Promise.resolve(rig);
    if (RIGS[rig]) return Promise.resolve(RIGS[rig]);
    if (!/[\/.]/.test(rig)) return Promise.resolve(null);   // an id nobody registered: draw the plain image
    return fetch(rig).then(r => { if (!r.ok) throw Error('CreatureMotion: rig ' + rig + ' ' + r.status); return r.json(); }).then(j => { RIGS[rig] = j; return j; });
  }
  const newCanvas = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };

  // ================================================================ building an asset (shared by every instance of one cutout and rig)
  // Catmull-Rom point between control points i and i + 1.
  function spline(pts, i, t) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[Math.min(pts.length - 1, i + 1)], p3 = pts[Math.min(pts.length - 1, i + 2)], t2 = t * t, t3 = t2 * t;
    const f = k => .5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (3 * p1[k] - 3 * p2[k] + p3[k] - p0[k]) * t3);
    return [f(0), f(1)];
  }
  // Turn a rig chain into stations: centre points with a half-width. The ribbon of triangles is hung on them.
  function buildChain(d, overlap) {
    const ctrl = d.chain, m = ctrl.length - 1, wd = k => Array.isArray(d.width) ? d.width[Math.min(k, d.width.length - 1)] : (d.width || 8), st = [];
    if (d.leg) {   // straight bones between joints; three stations round each joint so the bend is rounded
      for (let j = 0; j <= m; j++) {
        const J = ctrl[j], w = wd(j);
        if (j === 0 || j === m) { st.push({x: J[0], y: J[1], w, seg: j === 0 ? 0 : m - 1, u: j === 0 ? 0 : 1}); continue; }
        const A = ctrl[j - 1], B = ctrl[j + 1], la = Math.hypot(J[0] - A[0], J[1] - A[1]), lb = Math.hypot(B[0] - J[0], B[1] - J[1]);
        const ra = Math.min(.8 * w, .35 * la), rb = Math.min(.8 * w, .35 * lb);
        st.push({x: J[0] + (A[0] - J[0]) * ra / la, y: J[1] + (A[1] - J[1]) * ra / la, w, seg: j - 1, u: 1 - ra / la});
        st.push({x: J[0], y: J[1], w, seg: j, u: 0});
        st.push({x: J[0] + (B[0] - J[0]) * rb / lb, y: J[1] + (B[1] - J[1]) * rb / lb, w, seg: j, u: rb / lb});
      }
    } else {       // evenly spaced along a smooth curve through the control points
      const fine = [], cum = [0];
      for (let i = 0; i < m; i++) for (let k = 0; k < 12; k++) fine.push(spline(ctrl, i, k / 12).concat(i + k / 12));
      fine.push([ctrl[m][0], ctrl[m][1], m]);
      for (let i = 1; i < fine.length; i++) cum.push(cum[i - 1] + Math.hypot(fine[i][0] - fine[i - 1][0], fine[i][1] - fine[i - 1][1]));
      const L = cum[cum.length - 1], avgW = ctrl.reduce((s, _, k) => s + wd(k), 0) / ctrl.length, n = d.segments || clamp(Math.round(L / (1.1 * avgW)), 5, 24);
      for (let k = 0, i = 0; k <= n; k++) {
        const target = L * k / n; while (i < cum.length - 2 && cum[i + 1] < target) i++;
        const u = cum[i + 1] > cum[i] ? (target - cum[i]) / (cum[i + 1] - cum[i]) : 0, a = fine[i], b = fine[i + 1], cp = lerp(a[2], b[2], u), ci = Math.min(m - 1, Math.floor(cp));
        st.push({x: lerp(a[0], b[0], u), y: lerp(a[1], b[1], u), w: lerp(wd(ci), wd(ci + 1), cp - ci)});
      }
    }
    const n = st.length; let len = 0; st[0].s = 0;
    for (let i = 1; i < n; i++) { len += Math.hypot(st[i].x - st[i - 1].x, st[i].y - st[i - 1].y); st[i].s = len; }
    for (let i = 0; i < n; i++) {
      st[i].s /= len || 1;
      const a = st[Math.max(0, i - 1)], b = st[Math.min(n - 1, i + 1)], l = Math.hypot(b.x - a.x, b.y - a.y) || 1;
      st[i].tx = (b.x - a.x) / l; st[i].ty = (b.y - a.y) / l; st[i].ta = Math.atan2(st[i].ty, st[i].tx);
    }
    const seg = [];   // bone lengths and rest angles, for legs
    for (let j = 0; j < m; j++) seg.push({len: Math.hypot(ctrl[j + 1][0] - ctrl[j][0], ctrl[j + 1][1] - ctrl[j][1]), ang: Math.atan2(ctrl[j + 1][1] - ctrl[j][1], ctrl[j + 1][0] - ctrl[j][0])});
    return {st, n, len, joints: ctrl, seg, leg: !!d.leg, rootExt: d.rootCap != null ? d.rootCap : Math.max(overlap, st[0].w), tipExt: d.tipCap != null ? d.tipCap : st[n - 1].w};
  }
  // Rows of the ribbon: a cap behind the root, every station, a cap beyond the tip. Vertex 2r is the left end of row r, 2r + 1 the right end.
  function buildRibbon(ch, x0, y0, halfWidth) {
    const st = ch.st, n = ch.n, rows = [];
    const row = (i, ext) => ({i, ext, w: halfWidth(st[i], i)});
    rows.push(row(0, -ch.rootExt)); for (let i = 0; i < n; i++) rows.push(row(i, 0)); rows.push(row(n - 1, ch.tipExt));
    const R = rows.length, src = new Float32Array(R * 4), tris = [];
    for (let r = 0; r < R; r++) { const q = rows[r], s = st[q.i], cx = s.x + s.tx * q.ext, cy = s.y + s.ty * q.ext; src[r * 4] = cx - s.ty * q.w - x0; src[r * 4 + 1] = cy + s.tx * q.w - y0; src[r * 4 + 2] = cx + s.ty * q.w - x0; src[r * 4 + 3] = cy - s.tx * q.w - y0; }
    const tri = (i0, i1, i2) => {   // keep the inverse of the source edge matrix: the per-frame affine is then a few multiplications
      const xs = src[i0 * 2], ys = src[i0 * 2 + 1], dx1 = src[i1 * 2] - xs, dy1 = src[i1 * 2 + 1] - ys, dx2 = src[i2 * 2] - xs, dy2 = src[i2 * 2 + 1] - ys, det = dx1 * dy2 - dx2 * dy1;
      if (Math.abs(det) > 1e-6) tris.push({i0, i1, i2, xs, ys, a1: dy2 / det, a2: -dy1 / det, c1: -dx2 / det, c2: dx1 / det});
    };
    for (let r = 0; r < R - 1; r++) { tri(2 * r, 2 * r + 1, 2 * r + 2); tri(2 * r + 1, 2 * r + 3, 2 * r + 2); }
    return {rows, R, tris};
  }
  const polyPath = (g, poly, x0, y0) => { g.beginPath(); for (let i = 0; i < poly.length; i++) i ? g.lineTo(poly[i][0] - x0, poly[i][1] - y0) : g.moveTo(poly[i][0] - x0, poly[i][1] - y0); g.closePath(); };
  // The hard-edged region of a part, in black. grow < 0 shrinks it.
  function hardMask(p, bw, bh, x0, y0, grow, W, H) {
    const c = newCanvas(bw, bh), g = c.getContext('2d'); g.fillStyle = g.strokeStyle = '#000'; g.lineJoin = g.lineCap = 'round';
    if (p.rest) g.fillRect(0, 0, bw, bh);
    else if (Array.isArray(p.d.poly)) {
      polyPath(g, p.d.poly, x0, y0); g.fill();
      if (grow > 0) { g.lineWidth = 2 * grow; g.stroke(); }
      if (grow < 0) { g.globalCompositeOperation = 'destination-out'; g.lineWidth = -2 * grow; g.stroke(); }
    } else if (p.chain) {
      const st = p.chain.st;
      for (let i = 0; i < st.length - 1; i++) { const lw = st[i].w + st[i + 1].w + 2 * grow; if (lw <= 0) continue; g.lineWidth = lw; g.beginPath(); g.moveTo(st[i].x - x0, st[i].y - y0); g.lineTo(st[i + 1].x - x0, st[i + 1].y - y0); g.stroke(); }
    }
    return c;
  }
  // Soften a mask. Parts are cut a little larger than their outline and then softened, so a part is solid right up to its outline
  // and its fringe lies over the parent's own pixels: no see-through seam at rest, and nothing of the part left behind in the parent.
  function soften(c, f) {
    if (!(f > 0)) return c;
    const o = newCanvas(c.width, c.height), g = o.getContext('2d'), OFF = c.width + 64;
    g.shadowColor = '#000'; g.shadowBlur = f * 2; g.shadowOffsetX = OFF; g.drawImage(c, -OFF, 0); g.drawImage(c, -OFF, 0);
    return o;
  }

  function buildAsset(img, rig) {
    const W = rig.size ? rig.size[0] : img.naturalWidth, H = rig.size ? rig.size[1] : img.naturalHeight;
    const A = {img, rig, W, H, parts: [], by: {}, model: MODELS[rig.model] || MODELS.still};
    A.dir = rig.faces === 'left' ? -1 : 1;
    A.flips = rig.faces === 'left' || rig.faces === 'right';
    A.ppm = Math.max(W, H) / (rig.metres || 1);   // image pixels per metre
    A.ground = rig.ground != null ? rig.ground : H;
    Object.keys(rig.parts || {}).forEach((name, idx) => { const d = rig.parts[name], p = {name, d, idx, kids: [], parent: null, z: d.z != null ? d.z : idx, chain: null}; A.parts.push(p); A.by[name] = p; });
    if (!A.parts.length) { const p = {name: 'body', d: {}, idx: 0, kids: [], parent: null, z: 0, chain: null}; A.parts.push(p); A.by.body = p; }
    A.root = A.parts[0];
    for (const p of A.parts) {
      const d = p.d;
      if (p !== A.root) { p.parent = A.by[d.parent] || A.root; p.parent.kids.push(p); }
      p.rest = (!d.poly && !d.chain) || d.poly === 'rest';
      p.overlap = d.overlap != null ? d.overlap : d.chain ? (Array.isArray(d.width) ? d.width[0] : d.width || 8) : 0;
      if (d.chain) p.chain = buildChain(d, p.overlap);
      p.pivot = d.pivot ? d.pivot.slice() : d.chain ? d.chain[0].slice() : Array.isArray(d.poly) ? [d.poly.reduce((s, q) => s + q[0], 0) / d.poly.length, d.poly.reduce((s, q) => s + q[1], 0) / d.poly.length] : [W / 2, H / 2];
      p.feather = d.feather != null ? d.feather : 1;
      p.cut = d.cut != null ? d.cut : !(d.fill || d.clone);
    }
    for (const p of A.parts) if (p.parent && p.parent.chain) {   // which station of a chain parent this part rides on
      const st = p.parent.chain.st; let best = 0, bd = 1e9;
      for (let i = 0; i < st.length; i++) { const dd = p.d.at != null ? Math.abs(st[i].s - p.d.at) : Math.hypot(st[i].x - p.pivot[0], st[i].y - p.pivot[1]); if (dd < bd) { bd = dd; best = i; } }
      p.at = best;
    }
    const below = p => p.kids.reduce((a, k) => a.concat(k, below(k)), []);
    for (const p of A.parts) {   // sprites: the pixels of each part, cut once
      const d = p.d; let x0 = 0, y0 = 0, x1 = W, y1 = H;
      if (!p.rest) {
        const poly = Array.isArray(d.poly), pts = poly ? d.poly : p.chain.st.map(s => [s.x, s.y]), pw = poly ? 0 : Math.max.apply(null, p.chain.st.map(s => s.w));
        x0 = Math.min.apply(null, pts.map(q => q[0])) - pw; x1 = Math.max.apply(null, pts.map(q => q[0])) + pw; y0 = Math.min.apply(null, pts.map(q => q[1])) - pw; y1 = Math.max.apply(null, pts.map(q => q[1])) + pw;
        for (const k of p.kids) if (k.overlap) { x0 = Math.min(x0, k.pivot[0] - k.overlap); x1 = Math.max(x1, k.pivot[0] + k.overlap); y0 = Math.min(y0, k.pivot[1] - k.overlap); y1 = Math.max(y1, k.pivot[1] + k.overlap); }
        const m = p.feather * 2 + 2; x0 = Math.max(0, Math.floor(x0 - m)); y0 = Math.max(0, Math.floor(y0 - m)); x1 = Math.min(W, Math.ceil(x1 + m)); y1 = Math.min(H, Math.ceil(y1 + m));
      }
      const bw = Math.max(1, x1 - x0), bh = Math.max(1, y1 - y0), c = newCanvas(bw, bh), g = c.getContext('2d');
      const paint = () => { if (d.fill) { g.fillStyle = d.fill; g.fillRect(0, 0, bw, bh); } else if (d.clone) g.drawImage(img, d.clone[0] - x0, d.clone[1] - y0, W, H); else g.drawImage(img, -x0, -y0, W, H); };
      if (p.rest) paint();
      else { g.drawImage(soften(hardMask(p, bw, bh, x0, y0, p.feather + .5, W, H), p.feather), 0, 0); g.globalCompositeOperation = 'source-in'; paint(); }
      if (d.tint) { g.globalCompositeOperation = 'source-atop'; g.fillStyle = d.tint; g.fillRect(0, 0, bw, bh); }
      // Remove what the moving children own, then put back a disc at each direct child's pivot so a turning joint never opens a gap.
      g.globalCompositeOperation = 'destination-out';
      for (const k of below(p)) if (k.cut) g.drawImage(hardMask(Array.isArray(k.cut) ? {d: {poly: k.cut}} : k, bw, bh, x0, y0, 0, W, H), 0, 0);
      g.globalCompositeOperation = 'source-over';
      for (const k of p.kids) if (k.cut && k.overlap > 0) {
        g.save(); g.beginPath(); g.arc(k.pivot[0] - x0, k.pivot[1] - y0, k.overlap, 0, TAU); g.clip();
        if (Array.isArray(k.d.poly)) { polyPath(g, k.d.poly, x0, y0); g.clip(); }
        g.drawImage(img, -x0, -y0, W, H); g.restore();
      }
      p.sprite = c; p.x0 = x0; p.y0 = y0;
      if (p.chain) {
        const ch = p.chain, st = ch.st, pad = p.feather * 2 + 2; let hw = null;
        if (Array.isArray(d.poly)) {   // a ribbon just wide and long enough to carry the polygon: each station as wide as the outline near it
          hw = st.map(() => 0);
          const a = st[0], b = st[st.length - 1], poly = d.poly;
          for (let e = 0; e < poly.length; e++) {
            const q0 = poly[e], q1 = poly[(e + 1) % poly.length], steps = Math.max(1, Math.ceil(Math.hypot(q1[0] - q0[0], q1[1] - q0[1]) / 4));
            for (let k = 0; k < steps; k++) {
              const qx = lerp(q0[0], q1[0], k / steps), qy = lerp(q0[1], q1[1], k / steps); let best = 0, bd = 1e9;
              for (let i = 0; i < st.length; i++) { const dd = Math.hypot(qx - st[i].x, qy - st[i].y); if (dd < bd) { bd = dd; best = i; } }
              hw[best] = Math.max(hw[best], Math.abs((qx - st[best].x) * st[best].ty - (qy - st[best].y) * st[best].tx));
              ch.rootExt = Math.max(ch.rootExt, -((qx - a.x) * a.tx + (qy - a.y) * a.ty) + pad); ch.tipExt = Math.max(ch.tipExt, (qx - b.x) * b.tx + (qy - b.y) * b.ty + pad);
            }
          }
          hw = hw.map((v, i) => Math.max(v, hw[Math.max(0, i - 1)], hw[Math.min(hw.length - 1, i + 1)]) + pad);
        }
        p.ribbon = buildRibbon(ch, x0, y0, hw ? (s, i) => hw[i] : s => s.w + pad);
        p.pattern = g.createPattern(c, 'no-repeat');
      }
    }
    const depth = p => p.parent ? 1 + depth(p.parent) : 0;
    A.solve = A.parts.slice().sort((a, b) => depth(a) - depth(b) || a.idx - b.idx);   // parents before children
    A.order = A.parts.slice().sort((a, b) => a.z - b.z || a.idx - b.idx);              // back to front
    A.tris = A.parts.reduce((s, p) => s + (p.ribbon ? p.ribbon.tris.length : 0), 0);
    return A;
  }

  // ================================================================ a creature
  const PAD = [.25, .25, .25];   // extra canvas around the box: sides, top, bottom, as fractions of the box
  let scratchA = null, scratchB = null;
  const scratch = (which, w, h) => {
    let c = which ? scratchB : scratchA;
    if (!c) { c = newCanvas(Math.max(64, w), Math.max(64, h)); c.g = c.getContext('2d'); if (which) scratchB = c; else scratchA = c; }
    if (c.width < w || c.height < h) { c.width = Math.max(c.width, w); c.height = Math.max(c.height, h); }
    c.g.setTransform(1, 0, 0, 1, 0, 0); c.g.globalCompositeOperation = 'source-over'; c.g.globalAlpha = 1; c.g.clearRect(0, 0, w + 2, h + 2);
    return c;
  };
  const LIGHTS = {
    morning: {from: -.8, elevation: 22, front: .35, color: [255, 226, 186], strength: .8},
    noon: {from: .15, elevation: 72, front: .3, color: [255, 250, 240], strength: .55},
    evening: {from: .85, elevation: 12, front: .25, color: [255, 190, 130], strength: .95},
    overcast: {from: 0, elevation: 80, front: .2, color: [235, 240, 245], strength: .2}
  };

  function Creature(o) {
    const el = this.el = document.createElement('div'), cv = this.canvas = document.createElement('canvas');
    el.className = 'creature'; el.style.lineHeight = '0';
    cv.style.cssText = 'display:block;position:relative;pointer-events:none;max-width:none';
    el.appendChild(cv);
    this.ctx = cv.getContext('2d');
    this.asset = null; this.loaded = false; this.failed = null;
    this.seed = o.seed != null ? o.seed : Math.random() * 1000;
    this.light = typeof o.light === 'string' ? LIGHTS[o.light] : o.light || null;
    this.shadow = o.shadow === true ? {} : o.shadow || null;
    this.debug = !!o.debug; this.quality = o.quality || 1;
    this.params = o.params || null;
    this.speed = 0; this.travel = 0; this.behaviour = ''; this.frames = 0;
    this._t = null; this._w = {}; this._clock = {}; this._state = {};
    this.w = o.width || 0; this.h = o.height || 0; this.cw = this.ch = 0; this.rx = this.ry = 1;
    this.ready = Promise.all([loadImage(o.image, o.crossOrigin), loadRig(o.rig).catch(e => { if (typeof console !== 'undefined') console.warn(String(e.message || e) + ' (drawing the plain image)'); return null; })]).then(r => {
      if (this.dead) return this;
      const img = r[0], rig = r[1] || {parts: {}, model: 'still', faces: o.faces || 'front'};
      let per = ASSETS.get(img); if (!per) ASSETS.set(img, per = new Map());
      let A = per.get(rig); if (!A) per.set(rig, A = buildAsset(img, rig));
      this._bind(A); return this;
    }).catch(e => { this.failed = e; return this; });
    if (this.w) this.setSize(this.w, this.h);
  }
  const Cp = Creature.prototype;

  Cp._bind = function (A) {
    this.asset = A; this.loaded = true;
    this.model = A.model; this.behaviours = (A.rig.behaviours || A.model.behaviours || ['idle']).slice();
    this.p = Object.assign({}, A.model.defaults, A.rig.params, this.params);
    const pad = A.rig.pad || A.model.pad || PAD; this.pad = [pad[0], pad[1], pad[2] != null ? pad[2] : pad[1]];
    this.pose = A.parts.map(p => {
      const n = p.chain ? p.chain.n : 0;
      return {L: [1, 0, 0, 1], dx: 0, dy: 0, vx: 1, vy: 1, alpha: 1, ghost: 0, spread: 0, jit: 0, hide: false, M: [1, 0, 0, 1, 0, 0],
        ang: new Float32Array(n), ox: new Float32Array(n), oy: new Float32Array(n), sw: new Float32Array(n), ik: null,
        qx: new Float32Array(n), qy: new Float32Array(n), qa: new Float32Array(n), dst: p.ribbon ? new Float32Array(p.ribbon.R * 4) : null, J: p.chain ? p.chain.joints.map(j => j.slice()) : null};
    });
    if (!this.w) { this.w = A.W; this.h = A.H; }
    this.cw = 0; this.setSize(this.w, this.h);
  };

  Cp.setSize = function (w, h) {
    this.w = w; this.h = h || w;
    const el = this.el, cv = this.canvas; el.style.width = w + 'px'; el.style.height = this.h + 'px';
    if (!this.asset) return this;
    const pad = this.pad, cssW = w * (1 + 2 * pad[0]), cssH = this.h * (1 + pad[1] + pad[2]);
    cv.style.left = (-pad[0] * w) + 'px'; cv.style.top = (-pad[1] * this.h) + 'px'; cv.style.width = cssW + 'px'; cv.style.height = cssH + 'px';
    // Backing store: device pixels, no finer than the cutout itself, and reallocated only when the size has moved a fair way
    // (an animal that grows as you walk towards it would otherwise get a new canvas every frame).
    const dpr = Math.min(2, typeof devicePixelRatio === 'number' ? devicePixelRatio : 1) * this.quality, want = Math.min(dpr, 1.25 * this.asset.W / w);
    const have = this.cw / cssW, skew = this.cw ? Math.abs(this.cw / this.ch - cssW / cssH) / (cssW / cssH) : 1;
    if (!this.cw || have < want * .7 || have > want * 1.45 || skew > .01) {
      const bw = Math.max(8, Math.ceil(cssW * want / 8) * 8), bh = Math.max(8, Math.round(bw * cssH / cssW));
      if (bw !== cv.width || bh !== cv.height) { cv.width = bw; cv.height = bh; }
      this.cw = bw; this.ch = bh;
    }
    this.rx = this.cw / cssW; this.ry = this.ch / cssH;
    return this;
  };
  Cp.setLight = function (l) { this.light = typeof l === 'string' ? LIGHTS[l] : l || null; return this; };
  Cp.destroy = function () { this.dead = true; this.asset = null; if (this.el.parentNode) this.el.parentNode.removeChild(this.el); this.canvas.width = this.canvas.height = 1; };

  // ---------------------------------------------------------------- what a motion model may do to the pose
  function Pose(c) { this.c = c; }
  const Pp = Pose.prototype;
  Pp.has = function (n) { return !!this.c.asset.by[n]; };
  Pp.part = function (n) { return this.c.asset.by[n]; };
  Pp.ps = function (n) { const p = this.c.asset.by[n]; return p ? this.c.pose[p.idx] : null; };
  Pp.w = function (b) { return this.c._w[b] || 0; };
  // A clock that runs at `hz` cycles a second and keeps its place when the rate changes.
  Pp.clock = function (name, hz) { const k = this.c._clock; if (k[name] == null) k[name] = (this.state.phase || 0) + hash(this.seed + name.length * 3.1); k[name] += hz * this.dt; return k[name]; };
  Pp.rot = function (n, a) { const s = this.ps(n); if (!s || !a) return; const c = Math.cos(a), sn = Math.sin(a), L = s.L, a0 = L[0], b0 = L[1], c0 = L[2], d0 = L[3]; L[0] = c * a0 - sn * b0; L[1] = sn * a0 + c * b0; L[2] = c * c0 - sn * d0; L[3] = sn * c0 + c * d0; };
  Pp.lin = function (n, a, b, c, d) { const s = this.ps(n); if (!s) return; const L = s.L, a0 = L[0], b0 = L[1], c0 = L[2], d0 = L[3]; L[0] = a * a0 + c * b0; L[1] = b * a0 + d * b0; L[2] = a * c0 + c * d0; L[3] = b * c0 + d * d0; };
  // Scale by k along the unit direction (ux, uy), leaving the perpendicular alone; `sh` slides points along (vx, vy) in proportion to their distance along u.
  Pp.squash = function (n, ux, uy, k, sh, vx, vy) { sh = sh || 0; this.lin(n, 1 + (k - 1) * ux * ux + sh * (vx || 0) * ux, (k - 1) * ux * uy + sh * (vy || 0) * ux, (k - 1) * ux * uy + sh * (vx || 0) * uy, 1 + (k - 1) * uy * uy + sh * (vy || 0) * uy); };
  // Wings: points on the hinge line (direction a) stay put, the direction from hinge to wing tip (u) is scaled by k. k < 0 puts the wing on the other side of the hinge.
  Pp.hinge = function (n, ax, ay, ux, uy, k) { const det = ax * uy - ux * ay; if (Math.abs(det) < 1e-6) return; this.lin(n, (ax * uy - k * ux * ay) / det, ay * uy * (1 - k) / det, ax * ux * (k - 1) / det, (k * uy * ax - ay * ux) / det); };
  Pp.move = function (n, dx, dy) { const s = this.ps(n); if (s) { s.dx += dx; s.dy += dy; } };
  Pp.vis = function (n, sx, sy) { const s = this.ps(n); if (s) { s.vx *= sx; s.vy *= sy; } };
  Pp.alpha = function (n, a) { const s = this.ps(n); if (s) s.alpha *= a; };
  // Motion blur for a fast part: `copies` faint copies fanned over `spread` radians about the pivot, shuffled a little every frame.
  Pp.ghost = function (n, copies, spread) { const s = this.ps(n); if (s) { s.ghost = copies; s.spread = spread; s.jit = fract(this.t * 37.7 + this.seed); } };
  // Chains. f(s) is the turn of the chain at arc fraction s (0 root, 1 tip) relative to the photo.
  Pp.bend = function (n, f) { const p = this.c.asset.by[n], s = p && this.c.pose[p.idx]; if (!s || !p.chain) return; let prev = 0; const st = p.chain.st; for (let i = 0; i < st.length; i++) { const v = f(st[i].s, i); s.ang[i] += v - prev; prev = v; } };
  Pp.shift = function (n, f) { const p = this.c.asset.by[n], s = p && this.c.pose[p.idx]; if (!s || !p.chain) return; const st = p.chain.st, o = this._o; for (let i = 0; i < st.length; i++) { o[0] = o[1] = 0; f(st[i].s, o, st[i]); s.ox[i] += o[0]; s.oy[i] += o[1]; } };
  Pp.swell = function (n, f) { const p = this.c.asset.by[n], s = p && this.c.pose[p.idx]; if (!s || !p.chain) return; const st = p.chain.st; for (let i = 0; i < st.length; i++) s.sw[i] *= f(st[i].s); };
  // Legs: put the third joint (the foot) at image point (x, y). The two bones above fold like a knee; `toe` is the image-space angle of the toe bone (omit to keep the photo's).
  Pp.reach = function (n, x, y, toe, bendSign) { const s = this.ps(n); if (s) s.ik = {x, y, toe, sign: bendSign || 0}; };

  // ---------------------------------------------------------------- one frame
  Cp.update = function (t, state) {
    const A = this.asset; if (!A || this.dead) return this;
    state = state || this._state; this._state = state;
    let dt = this._t == null ? 0 : t - this._t; if (!(dt > 0)) dt = 0; if (dt > .1) dt = .1; this._t = t;
    const beh = this.behaviours.indexOf(state.behaviour) >= 0 ? state.behaviour : (A.rig.default || this.behaviours[0]);
    const k = this.behaviour ? 1 - Math.exp(-dt / .22) : 1; let sum = 0;
    for (const b of this.behaviours) { const cur = this._w[b] || 0; this._w[b] = cur + ((b === beh ? 1 : 0) - cur) * k; sum += this._w[b]; }
    for (const b of this.behaviours) this._w[b] /= sum || 1;
    this.behaviour = beh;
    // reset the pose
    for (const s of this.pose) { const L = s.L; L[0] = 1; L[1] = 0; L[2] = 0; L[3] = 1; s.dx = s.dy = 0; s.vx = s.vy = 1; s.alpha = 1; s.ghost = 0; s.hide = false; s.ik = null; s.ang.fill(0); s.ox.fill(0); s.oy.fill(0); s.sw.fill(1); }
    const P = this._P || (this._P = new Pose(this)); P._o = P._o || [0, 0];
    P.t = t; P.dt = dt; P.state = state; P.seed = this.seed; P.p = state.params ? Object.assign({}, this.p, state.params) : this.p; P.A = A; P.dir = A.dir; P.speed = state.speed != null ? state.speed : 1; P.out = 0;
    A.model.pose(P);
    this.speed = P.out / A.ppm; this.travel += this.speed * dt;
    this._solve(); this._draw(state); this.frames++;
    return this;
  };

  // Turn the pose into a matrix per rigid part and ribbon vertices per chain, parents first (parts are listed parents first).
  const TMP = [0, 0, 0, 0, 0, 0];
  Cp._solve = function () {
    const A = this.asset, I6 = [1, 0, 0, 1, 0, 0];
    for (const p of A.solve) {
      const s = this.pose[p.idx], par = p.parent, ps = par ? this.pose[par.idx] : null;
      let F = I6;
      if (par) {
        if (par.chain) { const i = p.at, st = par.chain.st[i]; F = mul(ps.M, mul([1, 0, 0, 1, ps.qx[i] - st.x, ps.qy[i] - st.y], rotAbout(ps.qa[i], st.x, st.y), TMP), s.F || (s.F = [])); }
        else F = ps.M;
      }
      const px = p.pivot[0], py = p.pivot[1], L = s.L;
      mul(F, [L[0], L[1], L[2], L[3], px - L[0] * px - L[2] * py + s.dx, py - L[1] * px - L[3] * py + s.dy], s.M);
      if (!p.chain) continue;
      const ch = p.chain, st = ch.st, n = ch.n, M = s.M, qx = s.qx, qy = s.qy, qa = s.qa;
      if (s.ik && ch.leg && ch.joints.length >= 3) this._leg(p, s);
      else {
        let a = 1, b = 0, c = 0, d = 1, e = 0, f = 0;   // running local matrix along the chain
        for (let i = 0; i < n; i++) {
          const x = st[i].x, y = st[i].y; qx[i] = a * x + c * y + e + s.ox[i]; qy[i] = b * x + d * y + f + s.oy[i];
          const g = s.ang[i]; if (g) { const cs = Math.cos(g), sn = Math.sin(g), r4 = x - cs * x + sn * y, r5 = y - sn * x - cs * y, na = a * cs + c * sn, nb = b * cs + d * sn, nc = -a * sn + c * cs, nd = -b * sn + d * cs; e = a * r4 + c * r5 + e; f = b * r4 + d * r5 + f; a = na; b = nb; c = nc; d = nd; }
        }
      }
      // how far each station has turned, from the tangent of the posed centre line
      for (let i = 0; i < n; i++) { const i0 = i ? i - 1 : 0, i1 = i < n - 1 ? i + 1 : n - 1; qa[i] = wrap(Math.atan2(qy[i1] - qy[i0], qx[i1] - qx[i0]) - st[i].ta); }
      // ribbon vertices in image space
      const rb = p.ribbon, dst = s.dst;
      for (let r = 0; r < rb.R; r++) {
        const row = rb.rows[r], i = row.i, cs = Math.cos(qa[i]), sn = Math.sin(qa[i]), tx = st[i].tx * cs - st[i].ty * sn, ty = st[i].tx * sn + st[i].ty * cs, w = row.w * s.sw[i];
        const cx = qx[i] + tx * row.ext, cy = qy[i] + ty * row.ext, lx = cx - ty * w, ly = cy + tx * w, rx = cx + ty * w, ry = cy - tx * w;
        dst[r * 4] = M[0] * lx + M[2] * ly + M[4]; dst[r * 4 + 1] = M[1] * lx + M[3] * ly + M[5]; dst[r * 4 + 2] = M[0] * rx + M[2] * ry + M[4]; dst[r * 4 + 3] = M[1] * rx + M[3] * ry + M[5];
      }
    }
  };
  // Two-bone reach for a leg, solved where the parent has put the hip. Fills the station positions in the part's own (pre-matrix) space.
  Cp._leg = function (p, s) {
    const ch = p.chain, J = ch.joints, m = J.length - 1, M = s.M, ik = s.ik, out = s.J;
    const det = M[0] * M[3] - M[1] * M[2] || 1;
    // target in the part's local space (inverse of M)
    const ux = ik.x - M[4], uy = ik.y - M[5], tx = (M[3] * ux - M[2] * uy) / det, ty = (-M[1] * ux + M[0] * uy) / det;
    const hx = J[0][0], hy = J[0][1], L1 = ch.seg[0].len, L2 = ch.seg[1].len;
    let dx = tx - hx, dy = ty - hy, dist = Math.hypot(dx, dy) || 1e-6; const reach = clamp(dist, Math.abs(L1 - L2) + .01, (L1 + L2) * .999);
    dx *= reach / dist; dy *= reach / dist;
    const base = Math.atan2(dy, dx), al = Math.acos(clamp((L1 * L1 + reach * reach - L2 * L2) / (2 * L1 * reach), -1, 1));
    // bend the way the photo bends if it is clearly bent, else the way the model says
    const cross = Math.sin(ch.seg[1].ang - ch.seg[0].ang); let sign = ik.sign || 1; if (Math.abs(cross) > .12 && !ik.force) sign = cross > 0 ? -1 : 1;
    const a1 = base + sign * al;
    out[0][0] = hx; out[0][1] = hy; out[1][0] = hx + L1 * Math.cos(a1); out[1][1] = hy + L1 * Math.sin(a1); out[2][0] = hx + dx; out[2][1] = hy + dy;
    // matrix M may turn the body; keep the foot at its own angle to the ground
    const turn = Math.atan2(M[1], M[0]);
    const toe = ik.toe != null && m >= 3 ? ik.toe - ch.seg[2].ang : 0;
    for (let j = 3; j <= m; j++) { const a = ch.seg[j - 1].ang - turn + toe; out[j][0] = out[j - 1][0] + ch.seg[j - 1].len * Math.cos(a); out[j][1] = out[j - 1][1] + ch.seg[j - 1].len * Math.sin(a); }
    const st = ch.st;
    for (let i = 0; i < ch.n; i++) { const a = out[st[i].seg], b = out[st[i].seg + 1]; s.qx[i] = lerp(a[0], b[0], st[i].u); s.qy[i] = lerp(a[1], b[1], st[i].u); }
  };

  Cp._draw = function (state) {
    const A = this.asset, g = this.ctx, cw = this.cw, ch = this.ch, pad = this.pad;
    const flip = A.flips && (state.facing || 1) * A.dir < 0;
    // image pixels -> canvas pixels
    const kx = this.w / A.W * this.rx, ky = this.h / A.H * this.ry, ox = pad[0] * this.w * this.rx, oy = pad[1] * this.h * this.ry;
    const B = this._B = flip ? [-kx, 0, 0, ky, ox + this.w * this.rx, oy] : [kx, 0, 0, ky, ox, oy];
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, cw, ch);
    const D = TMP, eps = .7;
    for (const p of A.order) {
      const s = this.pose[p.idx]; if (p.d.hide || s.hide || s.alpha <= 0) continue;
      g.globalAlpha = s.alpha;
      if (!p.chain) {
        const px = p.pivot[0], py = p.pivot[1], copies = s.ghost > 1 ? s.ghost : 1;
        for (let c = 0; c < copies; c++) {
          let M = s.M;
          if (copies > 1) { M = mul(s.M, rotAbout(s.spread * ((c + s.jit) / copies - .5), px, py)); g.globalAlpha = s.alpha * 1.7 / copies; }
          mul(B, M, D);
          // the sprite sits at (x0, y0); breathing-style visual scale is about the pivot and is not passed to children
          const vx = s.vx, vy = s.vy, e = D[0] * (px - vx * px + vx * p.x0) + D[2] * (py - vy * py + vy * p.y0) + D[4], f = D[1] * (px - vx * px + vx * p.x0) + D[3] * (py - vy * py + vy * p.y0) + D[5];
          g.setTransform(D[0] * vx, D[1] * vx, D[2] * vy, D[3] * vy, e, f); g.drawImage(p.sprite, 0, 0);
        }
        continue;
      }
      const rb = p.ribbon, dst = s.dst, tris = rb.tris; g.fillStyle = p.pattern;
      for (let r = 0, n4 = rb.R * 4; r < n4; r += 2) { const x = dst[r], y = dst[r + 1]; dst[r] = B[0] * x + B[4]; dst[r + 1] = B[3] * y + B[5]; }
      for (let k = 0; k < tris.length; k++) {
        const T = tris[k], u0 = dst[T.i0 * 2], v0 = dst[T.i0 * 2 + 1], u1 = dst[T.i1 * 2], v1 = dst[T.i1 * 2 + 1], u2 = dst[T.i2 * 2], v2 = dst[T.i2 * 2 + 1];
        const du1 = u1 - u0, du2 = u2 - u0, dv1 = v1 - v0, dv2 = v2 - v0;
        const a = du1 * T.a1 + du2 * T.a2, c = du1 * T.c1 + du2 * T.c2, b = dv1 * T.a1 + dv2 * T.a2, d = dv1 * T.c1 + dv2 * T.c2;
        // path in device space with every edge pushed out by `eps`, so neighbours overlap and no hairline shows; texture mapped by the triangle's own affine
        let n0x = v1 - v0, n0y = u0 - u1, n1x = v2 - v1, n1y = u1 - u2, n2x = v0 - v2, n2y = u2 - u0;   // edge normals 0-1, 1-2, 2-0
        const l0 = Math.hypot(n0x, n0y) || 1, l1 = Math.hypot(n1x, n1y) || 1, l2 = Math.hypot(n2x, n2y) || 1, sg = (du1 * dv2 - du2 * dv1) > 0 ? eps : -eps;
        n0x *= sg / l0; n0y *= sg / l0; n1x *= sg / l1; n1y *= sg / l1; n2x *= sg / l2; n2y *= sg / l2;
        // each corner moves along the sum of its two edge normals, scaled so both edges shift by eps (capped at sharp corners)
        let mk = 1 / Math.max(.3, 1 + (n2x * n0x + n2y * n0y) / (eps * eps));
        g.setTransform(1, 0, 0, 1, 0, 0); g.beginPath(); g.moveTo(u0 + (n2x + n0x) * mk, v0 + (n2y + n0y) * mk);
        mk = 1 / Math.max(.3, 1 + (n0x * n1x + n0y * n1y) / (eps * eps)); g.lineTo(u1 + (n0x + n1x) * mk, v1 + (n0y + n1y) * mk);
        mk = 1 / Math.max(.3, 1 + (n1x * n2x + n1y * n2y) / (eps * eps)); g.lineTo(u2 + (n1x + n2x) * mk, v2 + (n1y + n2y) * mk);
        g.setTransform(a, b, c, d, u0 - a * T.xs - c * T.ys, v0 - b * T.xs - d * T.ys); g.fill();
      }
    }
    g.globalAlpha = 1; g.setTransform(1, 0, 0, 1, 0, 0);
    const big = Math.max(this.w, this.h) >= 20;
    if (big && (this.light || this.shadow)) this._lightAndShadow(B);
    if (this.debug || state.debug) this._debug(B);
  };

  // Shade the drawn animal for a light direction, then lay its shadow on the ground behind it.
  Cp._lightAndShadow = function (B) {
    const A = this.asset, g = this.ctx, cw = this.cw, ch = this.ch, L = this.light, q = 3, sw = Math.ceil(cw / q), sh = Math.ceil(ch / q);
    const el = L ? clamp(L.elevation != null ? L.elevation : 45, 3, 90) * DEG : Math.PI / 4, from = L ? clamp(L.from || 0, -1, 1) : 0, str = L ? (L.strength != null ? L.strength : .7) : 0;
    // silhouette at a third of the size: soft when scaled back up
    const S = scratch(0, sw, sh), sg = S.g;
    sg.drawImage(this.canvas, 0, 0, cw, ch, 0, 0, sw, sh); sg.globalCompositeOperation = 'source-in'; sg.fillStyle = '#000'; sg.fillRect(0, 0, sw, sh);
    if (L && str > 0) {
      // direction towards the light on screen
      let lx = from * Math.cos(el), ly = -Math.sin(el); const ll = Math.hypot(lx, ly) || 1; lx /= ll; ly /= ll;
      const col = L.color || [255, 244, 225], cx = cw / 2, cy = ch / 2, R = .42 * Math.hypot(this.w * this.rx, this.h * this.ry);
      g.globalCompositeOperation = 'source-atop';
      const gr = g.createLinearGradient(cx - lx * R, cy - ly * R, cx + lx * R, cy + ly * R);
      gr.addColorStop(0, 'rgba(8,14,34,' + (.34 * str).toFixed(3) + ')'); gr.addColorStop(.55, 'rgba(' + col[0] + ',' + col[1] + ',' + col[2] + ',' + (.05 * str).toFixed(3) + ')'); gr.addColorStop(1, 'rgba(' + col[0] + ',' + col[1] + ',' + col[2] + ',' + (.2 * str).toFixed(3) + ')');
      g.fillStyle = gr; g.fillRect(0, 0, cw, ch);
      if (L.rim !== false) {
        // form: a soft dark band inside the edge that faces away from the light, a light band inside the edge that faces it
        const dd = Math.max(1.2, .035 * Math.max(this.w * this.rx, this.h * this.ry) / q), T = scratch(1, sw, sh), tg = T.g;
        tg.drawImage(S, 0, 0, sw, sh, 0, 0, sw, sh); tg.globalCompositeOperation = 'destination-out'; tg.drawImage(S, 0, 0, sw, sh, lx * dd, ly * dd, sw, sh);
        g.globalAlpha = .5 * str; g.drawImage(T, 0, 0, sw, sh, 0, 0, sw * q, sh * q);
        tg.globalCompositeOperation = 'source-over'; tg.clearRect(0, 0, sw, sh); tg.drawImage(S, 0, 0, sw, sh, 0, 0, sw, sh); tg.globalCompositeOperation = 'destination-out'; tg.drawImage(S, 0, 0, sw, sh, -lx * dd, -ly * dd, sw, sh);
        tg.globalCompositeOperation = 'source-in'; tg.fillStyle = 'rgb(' + col[0] + ',' + col[1] + ',' + col[2] + ')'; tg.fillRect(0, 0, sw, sh);
        g.globalAlpha = .42 * str; g.drawImage(T, 0, 0, sw, sh, 0, 0, sw * q, sh * q);
      }
      g.globalAlpha = 1;
    }
    const sd = this.shadow;
    if (sd) {
      const gy = B[3] * A.ground + B[5], op = sd.opacity != null ? sd.opacity : .34, hgt = Math.abs(B[3]) * A.H;
      g.globalCompositeOperation = 'destination-over';
      if (sd.type === 'blob') {
        const cx = cw / 2 - from * .08 * this.w * this.rx, rx = .46 * this.w * this.rx * (sd.width || 1), ry = Math.max(2, rx * .16);
        g.setTransform(1, 0, 0, ry / rx, cx, gy); const gr = g.createRadialGradient(0, 0, rx * .2, 0, 0, rx);
        gr.addColorStop(0, 'rgba(0,0,0,' + op + ')'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, rx, 0, TAU); g.fill();
      } else {
        // Flatten the silhouette onto the ground: each point slides sideways and a little up or down the screen in proportion to its height.
        const len = clamp(1 / Math.tan(el), .12, 1.5), front = L && L.front != null ? L.front : .3;
        let sx = -from * len, sy = -front * len * .33; if (Math.abs(sy) < .07) sy = sy < 0 ? -.07 : .07;
        // keep the whole shadow inside the canvas: its reach is capped by the padding at the sides
        const room = .95 * this.pad[0] * this.w * this.rx / (hgt || 1); sx = clamp(sx, -room, room);
        const roomUp = .8, roomDown = this.pad[2] * this.h * this.ry / (hgt || 1); sy = clamp(sy, -roomUp, roomDown);
        g.globalAlpha = op; g.setTransform(1, 0, -sx, -sy, sx * gy, gy * (1 + sy)); g.drawImage(S, 0, 0, sw, sh, 0, 0, sw * q, sh * q);
      }
      g.globalAlpha = 1;
    }
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over';
  };

  // Mesh, bones and reach targets, for rigging.
  Cp._debug = function (B) {
    const A = this.asset, g = this.ctx; g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.lineWidth = 1;
    const X = (x, y, M) => B[0] * (M[0] * x + M[2] * y + M[4]) + B[4], Y = (x, y, M) => B[3] * (M[1] * x + M[3] * y + M[5]) + B[5];
    for (const p of A.order) {
      const s = this.pose[p.idx], M = s.M;
      if (p.chain) {
        const rb = p.ribbon, d = s.dst; g.strokeStyle = 'rgba(0,255,255,.55)'; g.beginPath();
        for (const T of rb.tris) { g.moveTo(d[T.i0 * 2], d[T.i0 * 2 + 1]); g.lineTo(d[T.i1 * 2], d[T.i1 * 2 + 1]); g.lineTo(d[T.i2 * 2], d[T.i2 * 2 + 1]); g.closePath(); }
        g.stroke(); g.strokeStyle = '#ff0'; g.lineWidth = 2; g.beginPath();
        for (let i = 0; i < p.chain.n; i++) { const x = X(s.qx[i], s.qy[i], M), y = Y(s.qx[i], s.qy[i], M); i ? g.lineTo(x, y) : g.moveTo(x, y); }
        g.stroke(); g.lineWidth = 1; g.fillStyle = '#f0f';
        if (p.chain.leg && s.ik) for (const j of s.J) g.fillRect(X(j[0], j[1], M) - 2.5, Y(j[0], j[1], M) - 2.5, 5, 5);
        if (s.ik) { g.strokeStyle = '#f00'; g.beginPath(); g.arc(B[0] * s.ik.x + B[4], B[3] * s.ik.y + B[5], 5, 0, TAU); g.stroke(); }
      } else if (Array.isArray(p.d.poly)) {
        g.strokeStyle = 'rgba(0,255,120,.8)'; g.beginPath(); p.d.poly.forEach((q, i) => i ? g.lineTo(X(q[0], q[1], M), Y(q[0], q[1], M)) : g.moveTo(X(q[0], q[1], M), Y(q[0], q[1], M))); g.closePath(); g.stroke();
      }
      g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.beginPath(); g.arc(X(p.pivot[0], p.pivot[1], M), Y(p.pivot[0], p.pivot[1], M), 3, 0, TAU); g.fill(); g.stroke();
    }
    const gy = B[3] * A.ground + B[5]; g.strokeStyle = 'rgba(255,120,0,.7)'; g.beginPath(); g.moveTo(0, gy); g.lineTo(this.cw, gy); g.stroke();
  };

  // ================================================================ motion models
  // Each model: {behaviours, defaults, pose(P)}. Numbers with a source are cited in docs/creature-motion.md; the rest are marked there as estimates.
  MODELS.still = {behaviours: ['idle'], defaults: {}, pose() {}};

  // Shared: breathing as a visual swell of the trunk. Rates differ by class and are set per model.
  function breathe(P, part, hz, amp) { const b = Math.sin(TAU * hz * P.t + P.seed); P.vis(part, 1 + amp * .5 * b, 1 + amp * b); return b; }

  // Shared: walking on legs. Each leg {name, phase}; returns the body drop that keeps every foot reachable.
  // One stride = one cycle of the gait clock. A foot is on the ground for `duty` of the stride, moving back under the body at
  // body speed, then swings forward lifted. Stride length follows from the stance travel: 2 * step / duty.
  function walkLegs(P, legs, cyc, ww, o) {
    const A = P.A, dir = P.dir; let drop = 0, front = 0, rear = 0;
    for (const leg of legs) {
      const p = A.by[leg.name]; if (!p || !p.chain || !p.chain.leg) continue;
      const J = p.chain.joints, ik = Math.min(2, J.length - 1), rest = J[ik], hip = J[0], L = p.chain.seg[0].len + (ik > 1 ? p.chain.seg[1].len : 0);
      const home = p.d.home || [hip[0] + dir * (o.lead || 0) * L, rest[1]], step = (leg.step || o.step) * L, lift = o.lift * L;
      const u = fract(cyc - leg.phase), beta = o.duty; let x, y = 0, pitch = 0;
      const restToe = J.length > 3 ? p.chain.seg[2].ang : 0, flatToe = p.d.toeAngle != null ? p.d.toeAngle * DEG : restToe;
      if (u < beta) x = step * (1 - 2 * u / beta);
      else { const v = (u - beta) / (1 - beta), e = v * v * (3 - 2 * v); x = -step + 2 * step * e; y = lift * Math.pow(Math.sin(Math.PI * v), o.liftShape || 1); pitch = (o.toe || 0) * Math.sin(Math.PI * Math.min(1, v * 1.25)); }
      const tx = lerp(rest[0], home[0] + dir * x, ww), ty = lerp(rest[1], home[1] - y, ww);
      P.reach(leg.name, tx, ty, restToe + wrap(flatToe + dir * pitch - restToe) * ww, leg.bend * dir);
      // how far the hip must sink for this leg to reach
      const hdx = tx - hip[0], hdy = ty - hip[1], maxV = Math.sqrt(Math.max(0, L * L * .985 - hdx * hdx)), need = Math.max(0, hdy - maxV);
      if (leg.fore) front = Math.max(front, need); else rear = Math.max(rear, need);
      drop = Math.max(drop, need);
      leg.u = u; leg.x = x;
    }
    return {drop, front, rear};
  }

  // ---------------------------------------------------------------- waders: herons, egrets, ibises, storks
  MODELS.wader = {
    behaviours: ['stand', 'walk', 'forage'],
    pad: [.5, .12, .12],
    defaults: {strideHz: .8, duty: .7, step: .36, lift: .2, toe: .9, headHold: .62, headBob: 1, breathHz: .3, lookHz: .45, lean: 2.5, probeHz: 1.6, probeDepth: .05},
    pose(P) {
      const p = P.p, A = P.A, dir = P.dir, t = P.t, sd = P.seed, ww = P.w('walk') + P.w('forage') * .6, wf = P.w('forage');
      const cyc = P.clock('gait', p.strideHz * P.speed * (ww > .02 ? 1 : 0));
      const legs = [{name: 'legN', phase: 0, bend: 1}, {name: 'legF', phase: .5, bend: 1}];
      const g = walkLegs(P, legs, cyc, ww, p);
      const legLen = A.by.legN && A.by.legN.chain ? A.by.legN.chain.seg[0].len + A.by.legN.chain.seg[1].len : A.H * .3;
      const stepLen = p.step * legLen / p.duty;   // ground covered per step (half a stride), image px
      P.out = 2 * stepLen * p.strideHz * P.speed * ww;
      // trunk: sinks so the legs reach, leans into the walk, shifts weight when standing
      const sway = noise(t * .23, sd) * (1 - ww);
      P.move('body', dir * sway * .004 * A.W, g.drop + .004 * A.H * Math.sin(TAU * 2 * cyc) * ww);
      P.rot('body', dir * (p.lean * ww * DEG + .6 * DEG * Math.sin(TAU * 2 * cyc + 1) * ww) + sway * .7 * DEG);
      breathe(P, 'body', p.breathHz, .012);
      // head-bobbing: the head is held still in space while the body moves on (hold), then thrust forward to a new place, once per step
      // (the thrust starts as the swinging foot lands and both feet are down: Nyakatura and Andrada 2014; one bob per step in herons: Fujita and Kawakami 2003)
      const h = p.headHold, us = fract(2 * cyc + h), amp = stepLen * h * p.headBob;
      const hb = (us < h ? .5 - us / h : -.5 + smooth((us - h) / (1 - h))) * amp * ww;
      // standing: slow neck sway and sudden small looks
      const look = sacc(t, p.lookHz, sd + 5, .14), nod = noise(t * .31, sd + 9);
      const probe = wf * (.5 + .5 * Math.sin(TAU * p.probeHz * t + sd)) * (.6 + .4 * noise(t * .7, sd + 2));
      P.shift('neck', (s, o) => { const k = smooth(s); o[0] = dir * (hb + nod * .012 * A.W * (1 - ww)) * k; o[1] = (-g.drop * .85 + probe * p.probeDepth * A.H + look * .004 * A.H) * k; });
      P.rot('head', dir * (look * 3.5 + nod * 2 + probe * 7) * DEG);
      if (P.has('tail')) P.rot('tail', dir * (1.5 * Math.sin(TAU * 2 * cyc) * ww + noise(t * .5, sd + 3)) * DEG);
    }
  };

  // Rig axis: unit vector from head to tail, and its left-hand normal. Defaults to straight down the image.
  function axisOf(A) { const ax = A.rig.axis; if (!ax) return [0, 1]; const dx = ax[1][0] - ax[0][0], dy = ax[1][1] - ax[0][1], l = Math.hypot(dx, dy) || 1; return [dx / l, dy / l]; }
  // Bursts of wingbeats with glides between: 1 while beating, 0 while gliding, eased at the edges. `glide` is the share of time spent gliding.
  function flapEnvelope(t, sd, period, glide) {
    if (!(glide > 0)) return 1; if (glide >= 1) return 0;
    const g = fract(t / period + hash(sd + 11) + .15 * noise(t * .31, sd + 4)), on = 1 - glide, e = Math.min(.12, on * .4, glide * .4);
    return smooth(g / e) * (1 - smooth((g - on) / e));
  }

  // ---------------------------------------------------------------- butterflies (and moths at rest)
  // view 'top': the cutout shows both wings spread; they beat about the body axis, so each wing narrows towards the body as it rises or falls.
  // view 'side': wings closed over the back; the wing opens down through the body line and back.
  MODELS.butterfly = {
    behaviours: ['flutter', 'glide', 'rest'],
    pad: [.12, .22, .22],
    defaults: {view: 'top', flapHz: 11, amp: 103, mid: 16, glide: .3, burst: 7, glideAngle: 22, tilt: .2, bob: .035, baskHz: .22, baskOpen: 28},
    pose(P) {
      const p = P.p, A = P.A, t = P.t, sd = P.seed, a = axisOf(A), ux = -a[1], uy = a[0];
      const wr = P.w('rest'), wg = P.w('glide');
      const beat = P.clock('beat', p.flapHz * P.speed * (1 - wr));
      const env = flapEnvelope(t, sd, p.burst / p.flapHz / Math.max(.05, 1 - p.glide), p.glide) * (1 - wg) * (1 - wr);
      const stroke = p.mid + .5 * p.amp * Math.sin(TAU * beat), hold = p.glideAngle + 5 * noise(t * 1.3, sd);
      // perched: slow basking movement, wings easing open and shut
      const bask = p.view === 'side' ? 90 - p.baskOpen * (.5 + .5 * Math.sin(TAU * p.baskHz * t + sd)) * smooth(.5 + noise(t * .13, sd + 1)) : p.baskOpen * (.5 + .5 * Math.sin(TAU * p.baskHz * t + sd));
      const phi = (wr * bask + (1 - wr) * (env * stroke + (1 - env) * hold)) * DEG;
      if (p.view === 'side') {
        // the photo shows the wing upright (90 degrees). Height on screen goes with the sine of the stroke angle; below zero the wing shows under the body.
        const k = Math.sin(phi);
        for (const n of ['wing', 'wingF']) { const w = A.by[n]; if (!w) continue; if (w.d.tip) { const tx = w.d.tip[0] - w.pivot[0], ty = w.d.tip[1] - w.pivot[1], tl = Math.hypot(tx, ty) || 1; P.hinge(n, a[0], a[1], tx / tl, ty / tl, n === 'wingF' ? k * .96 : k); } else P.squash(n, ux, uy, k, 0); }
      } else {
        const k = Math.cos(phi), sh = p.tilt * Math.sin(phi);
        for (const n of ['wingL', 'wingR']) { const w = A.by[n]; if (!w) continue; const side = Array.isArray(w.d.poly) && ((w.d.poly[Math.floor(w.d.poly.length / 3)][0] - w.pivot[0]) * ux + (w.d.poly[Math.floor(w.d.poly.length / 3)][1] - w.pivot[1]) * uy) < 0 ? -1 : 1; P.squash(n, ux, uy, k, -sh * side, a[0], a[1]); }
      }
      // the body rides the wingbeat: up as the wings press down
      const size = Math.max(A.W, A.H), fly = 1 - wr;
      P.move('body', 0, -p.bob * size * Math.cos(TAU * beat) * env + .012 * size * noise(t * 1.7, sd + 2) * fly);
      P.rot('body', (3 * Math.sin(TAU * beat + 1) * env + 4 * noise(t * .9, sd + 6) * fly) * DEG);
      for (const n of ['antL', 'antR']) P.bend(n, s => (6 * noise(t * 1.1 + (n === 'antL' ? 0 : 5), sd + 8) + 3 * Math.sin(TAU * beat) * env) * DEG * s);
      P.out = 0;
    }
  };

  // ---------------------------------------------------------------- dragonflies
  // Wings are stiff and beat far faster than the screen refreshes, so in flight they are drawn as a blurred fan; the body darts and hangs.
  MODELS.dragonfly = {
    behaviours: ['hover', 'dart', 'perch'],
    pad: [.2, .25, .25],
    defaults: {flapHz: 39, amp: 38, copies: 9, jitter: .012, abdomenHz: 1.1, lookHz: 1.2},
    pose(P) {
      const p = P.p, A = P.A, t = P.t, sd = P.seed, wp = P.w('perch'), fly = 1 - wp, size = Math.max(A.W, A.H);
      const beat = P.clock('beat', p.flapHz * P.speed * fly);
      for (const n of Object.keys(A.by)) if (/^wing/.test(n)) {
        // one sharp wing at the stroke's present place plus a faint fan across the stroke
        P.rot(n, (1.5 * noise(t * .6, sd + n.length) * wp) * DEG * (/R/.test(n) ? -1 : 1));
        if (fly > .05) P.ghost(n, p.copies, p.amp * DEG * fly);
      }
      // hovering is never still: small quick shifts and a slow drift
      P.move('body', size * p.jitter * (noise(t * 9, sd) + 2 * noise(t * 1.3, sd + 1)) * fly, size * p.jitter * (noise(t * 8, sd + 2) + 2 * noise(t * 1.1, sd + 3)) * fly);
      P.rot('body', (3 * noise(t * 2.2, sd + 4) * fly + 8 * P.w('dart') * noise(t * 3, sd + 5)) * DEG);
      // abdomen pumps as it breathes, and curls a little
      P.bend('abdomen', s => (2.5 * Math.sin(TAU * p.abdomenHz * t + sd) + 3 * noise(t * .4, sd + 6)) * DEG * s);
      if (P.has('head')) P.rot('head', 9 * sacc(t, p.lookHz, sd + 7, .06) * DEG);
      P.out = 0;
    }
  };

  // ---------------------------------------------------------------- birds on the wing
  // view 'below': both wings spread (soaring raptors and vultures seen from below or above). Wings are chains from shoulder to tip.
  // view 'side': the bird seen side-on; the near wing is a rigid part that swings through the body line, with an outer part that folds on the upstroke.
  MODELS.flyer = {
    behaviours: ['soar', 'flap', 'hover', 'glide'],
    pad: [.16, .3, .3],
    defaults: {view: 'below', flapHz: 3, amp: 34, burst: 4, every: 7, bank: .07, tipFlex: 7, fold: 26, lag: .18, tailTwist: 7, lookHz: .35, bob: .03, pitch: 3, hoverRate: 1.3, hoverAmp: 24, fan: .4, tuck: .08},
    pose(P) {
      const p = P.p, A = P.A, t = P.t, sd = P.seed, ax = axisOf(A), size = Math.max(A.W, A.H), dir = P.dir;
      // hover: beating all the time on the spot, tail fanned and working, head held still. glide: wings set and drawn in a little, tail closed.
      const wflap = P.w('flap'), wh = P.w('hover'), wg = P.w('glide'), beat = P.clock('beat', p.flapHz * P.speed * (1 + (p.hoverRate - 1) * wh));
      const amp = p.amp * (1 - wh) + p.hoverAmp * wh;
      // soaring birds flap in short bursts; in 'flap' the beat is continuous
      const burst = p.burst > 0 ? flapEnvelope(t, sd, p.every, 1 - Math.min(.9, p.burst / p.flapHz / p.every)) : 0;
      const env = wflap + wh + Math.max(0, 1 - wflap - wh - wg) * burst, ph = TAU * beat;
      const roll = noise(t * .11, sd), gust = noise(t * .7, sd + 1);
      if (p.view === 'side') {
        // Each wing swings about its hinge (the line where it joins the body). The photo catches it `wingAngle` degrees above the body line;
        // its length on screen goes with the sine of the stroke angle, and below zero it shows under the body.
        const a0 = (p.wingAngle != null ? p.wingAngle : 55) * DEG, glideA = (p.glideAngle != null ? p.glideAngle : 8) * DEG;
        const strokeAt = lagc => env * ((p.mid != null ? p.mid : 6) * DEG + amp * DEG * Math.sin(ph - lagc)) + (1 - env) * glideA;
        const up = Math.max(0, Math.cos(ph)) * env;   // 1 while the wing is rising fastest
        for (const n of ['wingF', 'wing']) {
          const w = A.by[n]; if (!w) continue;
          const hn = n === 'wing' ? 'hand' : 'handF', h = A.by[hn], hg = w.d.hinge || [[w.pivot[0], w.pivot[1]], [w.pivot[0] + ax[0], w.pivot[1] + ax[1]]];
          let hx = hg[1][0] - hg[0][0], hy = hg[1][1] - hg[0][1]; const hl = Math.hypot(hx, hy) || 1; hx /= hl; hy /= hl;
          const tip = w.d.tip || (h ? h.pivot : [w.pivot[0] - hy * 50, w.pivot[1] + hx * 50]); let ux = tip[0] - w.pivot[0], uy = tip[1] - w.pivot[1]; const ul = Math.hypot(ux, uy) || 1; ux /= ul; uy /= ul;
          const st = strokeAt(n === 'wingF' ? .35 : 0), k = Math.sin(st) / Math.sin(a0);
          P.hinge(n, hx, hy, ux, uy, k);
          // outer wing: sweeps back towards the tail and shortens while the wing rises
          // and opens forward again on the way down, so the wing is at full stretch under the body
          if (h) { P.rot(hn, dir * (-p.fold * up * (k >= 0 ? 1 : -1) + (p.spread || 0) * smooth(-k * 2)) * DEG); P.squash(hn, ux, uy, 1 - .3 * up, 0); }
        }
        P.move('body', 0, -p.bob * size * Math.cos(ph - .6) * env + .006 * size * gust);
        P.rot('body', dir * (p.pitch * Math.sin(ph + .4) * env + 1.2 * roll) * DEG);
        // tail, trailing legs and neck ride the beat a little; the head is held steady against the body's pitching
        const swing = (n, deg) => { const q = A.by[n]; if (!q) return; if (q.chain) P.bend(n, s => deg * DEG * s); else P.rot(n, deg * DEG); };
        swing('tail', dir * (4 * Math.sin(ph + 1.2) * env + 3 * gust));
        swing('legs', -dir * (3.5 * Math.sin(ph + 2) * env + 2 * gust));
        swing('neck', -dir * (p.pitch * Math.sin(ph + .4) * env + 1.2 * roll) * 1.2);
        swing('head', -dir * (p.pitch * Math.sin(ph + .4) * env));
      } else {
        for (const n of ['wingL', 'wingR']) {
          const w = A.by[n]; if (!w || !w.chain) continue;
          const st = w.chain.st, r = st[0], e = st[st.length - 1], sx = e.x - r.x, sy = e.y - r.y, sl = Math.hypot(sx, sy) || 1, ax0 = sx / sl, ay0 = sy / sl;
          const back = ax0 * ax[1] - ay0 * ax[0] > 0 ? 1 : -1, side = n === 'wingL' ? -1 : 1;
          const flutter = noise(t * .9, sd + (side > 0 ? 20 : 30));
          // span as seen from below shortens as the wing rises or falls; the outer wing lags the inner
          P.shift(n, (s, o, q) => {
            const stroke = env * amp * DEG * Math.sin(ph - p.lag * TAU * s), k = Math.cos(stroke * (.35 + .65 * s)) * (1 + side * p.bank * roll * (1 - wh)) * (1 - .012 * (1 + flutter) * s) * (1 - p.tuck * wg), along = (q.x - r.x) * ax0 + (q.y - r.y) * ay0;
            o[0] = (k - 1) * along * ax0; o[1] = (k - 1) * along * ay0;
          });
          // wrist: the hand sweeps back on the upstroke; soaring, the tips flex and feather in the moving air
          P.bend(n, s => back * (p.fold * Math.max(0, Math.cos(ph - p.lag * TAU)) * env + p.tipFlex * (.35 + .65 * flutter) * (1 - env * .5) + 3 * side * roll) * DEG * smooth((s - .45) / .5));
        }
        P.rot('body', (3.5 * roll * (1 - wh) + 1.2 * gust) * DEG);
        P.move('body', .004 * size * noise(t * 1.9, sd + 14) * wh, -p.bob * size * Math.cos(ph - .6) * env * (1 - .6 * wh) + .004 * size * noise(t * 2.3, sd + 15) * wh);
        // tail: steers. A forked tail (parts tailA, tailB) also opens and closes like scissors
        for (const n in A.by) if (/^tail/.test(n)) {
          const fork = n === 'tailA' ? 1 : n === 'tailB' ? -1 : 0;
          P.bend(n, s => (p.tailTwist * noise(t * (.45 + 1.6 * wh), sd + 2) + 5 * roll + fork * p.tailTwist * .8 * noise(t * .3, sd + 12)) * DEG * s);
          if (A.by[n].chain) P.swell(n, s => 1 + (p.fan * wh * (1 + .15 * noise(t * 2.1, sd + 13)) - p.tuck * 3 * wg) * s);
        }
        const hl = (10 * sacc(t, p.lookHz, sd + 3, .25) * (1 - wh) - (3.5 * roll * (1 - wh) + 1.2 * gust)) * DEG;   // the head stays level while the body rolls
        if (A.by.head && !A.by.head.chain) P.rot('head', hl); else P.bend('head', s => hl * s);
        P.bend('neck', s => hl * s);
      }
      P.out = 0;
    }
  };

  // ---------------------------------------------------------------- four legs: mammals, crocodilians, lizards, turtles
  // Footfall order as the fraction of the stride at which each foot lands. N = side nearer the camera, F = far side.
  const GAITS = {
    walk: {legHN: 0, legFN: .25, legHF: .5, legFF: .75},    // lateral sequence: a hind foot, then the fore foot on the same side
    trot: {legHN: 0, legFF: 0, legFN: .5, legHF: .5},       // diagonal pairs together
    highwalk: {legHN: 0, legFN: .465, legHF: .5, legFF: .965},   // alligator walking trot: fore foot lands 46.5% of a stride after the hind foot on its side (Willey et al. 2004)
    bound: {legHN: 0, legHF: .03, legFN: .42, legFF: .45}   // both hind feet, then both fore feet
  };
  function fourLegs(P, o) {
    const p = P.p, A = P.A, dir = P.dir, t = P.t, sd = P.seed, size = Math.max(A.W, A.H);
    const gait = GAITS[o.gait] || GAITS.walk, mv = o.move, cyc = P.clock('gait', o.hz * (mv > .02 ? 1 : 0));
    const legs = [];
    for (const n in gait) {
      const part = A.by[n]; if (!part) continue; const fore = n[3] === 'F' && n.length === 5 ? n[3] === 'F' : false;
      const isFore = n.charAt(3) === 'F', phase = gait[n];
      if (part.chain && part.chain.leg && part.chain.joints.length >= 3) legs.push({name: n, phase, fore: isFore, bend: part.d.bend != null ? part.d.bend : (isFore ? p.bendFore : p.bendHind), step: part.d.step});
      else { // a leg we cannot fold (hidden behind the body, or too short): swing it from its root
        const u = fract(cyc - phase), sw = u < o.duty ? 1 - 2 * u / o.duty : -1 + 2 * smooth((u - o.duty) / (1 - o.duty));
        if (part.chain) P.bend(n, s => dir * -sw * (p.swing || 14) * DEG * mv * (s > 0 ? 1 : 1)); else P.rot(n, dir * -sw * (p.swing || 14) * DEG * mv);
      }
    }
    const g = walkLegs(P, legs, cyc, mv, {step: o.step, lift: o.lift, duty: o.duty, toe: p.toe || 0, lead: p.lead || 0, liftShape: 1});
    const ref = legs.length ? A.by[legs[0].name].chain : null, L = ref ? ref.seg[0].len + ref.seg[1].len : size * .2;
    P.out = 2 * o.step * L / o.duty * o.hz * mv;
    return {cyc, drop: g, legs, L};
  }
  MODELS.quadruped = {
    behaviours: ['stand', 'walk', 'bound', 'graze', 'sit', 'hop'],
    pad: [.45, .25, .12],
    defaults: {gait: 'walk', strideHz: 1.1, duty: .64, step: .3, lift: .14, bendFore: -1, bendHind: 1, boundHz: 2.6, hop: .22, nod: .012, tailSway: 8, tailWave: 0, spine: 0, breathHz: .5, breath: .012, lookHz: .3, headTurn: 5, pitch: 1, swing: 14,
      grazeAngle: 95, grazeReach: .06, grazeRest: 0, chewHz: 1.6, chew: 1, neckSway: .01, hopEvery: 1.3, hopDur: .34, hopHeight: .12, hopLen: .5, earEvery: 3.1, whiskerHz: 7, tailFlick: 1},
    pose(P) {
      const p = P.p, A = P.A, dir = P.dir, t = P.t, sd = P.seed, size = Math.max(A.W, A.H);
      const ww = P.w('walk') + P.w('trot'), wb = P.w('bound'), mv = ww + wb, wgz = P.w('graze'), whop = P.w('hop');
      const bounding = wb > ww, o = bounding ? {gait: 'bound', hz: p.boundHz * P.speed, duty: .3, step: p.step * 1.5, lift: p.lift * 2.2, move: mv} : {gait: P.w('trot') > P.w('walk') ? 'trot' : p.gait, hz: p.strideHz * P.speed, duty: p.duty, step: p.step, lift: p.lift, move: mv};
      const r = fourLegs(P, o), cyc = r.cyc, ph = TAU * cyc, g = r.drop;
      // trunk: sinks so every foot reaches, rocks between fore and hind support; in a bound it arcs through the air and the back flexes
      const air = bounding ? Math.max(0, Math.sin(Math.PI * clamp((fract(cyc) - .3) / .5, 0, 1))) : 0;
      const hopY = -p.hop * size * air * wb, flex = bounding ? Math.sin(ph + .6) * wb : 0;
      // a short hop without visible legs (a sitting viscacha, a rabbit): crouch, spring up and forward in an arc, land and settle
      // While it is not hopping the hop clock is parked just before the crouch, so a host that asks for a hop now and then gets a whole one.
      const hk = P.clock('hop', (whop > .02 ? 1 : 0) / p.hopEvery); if (!(whop > .02)) P.c._clock.hop = Math.floor(hk) + .84;
      const hc = fract(hk), hd = p.hopDur / p.hopEvery, inAir = hc < hd ? hc / hd : -1;
      const arc = inAir < 0 ? 0 : Math.sin(Math.PI * inAir), crouch = (smooth((hc - (1 - .16)) / .16) + (inAir < 0 ? 1 - smooth((hc - hd) / .1) : 0)) * whop;
      if (whop > .02) { const st = (.07 * arc - .06 * crouch) * whop; P.lin('body', 1 - st * .6, 0, 0, 1 + st); if (inAir >= 0) P.out = p.hopLen * size / p.hopDur * whop; }
      P.move('body', 0, g.drop * (1 - wb) + hopY - p.hopHeight * size * arc * whop);
      P.rot('body', dir * ((g.rear - g.front) / (size * .5) * p.pitch * (1 - wb) + 9 * DEG * flex - 7 * DEG * (inAir < 0 ? 0 : Math.cos(Math.PI * inAir)) * whop) + noise(t * .2, sd) * .5 * DEG * (1 - mv));
      breathe(P, 'body', p.breathHz * (1 + 1.5 * mv), p.breath);
      // head: counter-moves to the trunk so the eyes stay level, nods once per fore step in a walk, looks about when standing
      const look = sacc(t, p.lookHz, sd + 5, .3) * (1 - .6 * mv) * (1 - .8 * wgz), nod = Math.sin(2 * ph + 1) * ww;
      // grazing: the neck swings the head down to the ground, the muzzle works at the grass, and now and then the head comes up to look and chew
      // A photo taken with the head already at the grass (grazeRest 1) is lifted from there instead of lowered: gz runs from 0, as photographed, to -0.75.
      const up = bump(event(t, 9, sd + 21, 2.6)), down = wgz * (1 - .75 * smooth(up * 1.6)), chew = Math.sin(TAU * p.chewHz * t + sd) * wgz * p.chew, gz = down - p.grazeRest * wgz;
      const neckMove = (s, oo) => { const k = smooth(s); oo[0] = dir * (look * p.neckSway + p.grazeReach * .5 * gz) * size * k; oo[1] = (nod * p.nod * size - g.drop * .5 * (1 - wb) - hopY * .15 + p.grazeReach * size * gz) * k; };
      if (A.by.neck && A.by.neck.chain) { P.shift('neck', neckMove); P.bend('neck', s => dir * (-8 * flex * s + (p.grazeAngle * gz + 2.5 * chew * down) * smooth(s * 1.15)) * DEG); }
      else if (P.has('neck')) P.rot('neck', dir * (2 * nod + look * 2 - 8 * flex + p.grazeAngle * gz) * DEG);
      P.rot('head', dir * (look * p.headTurn + 2.5 * nod - 6 * flex + 3 * chew * (1 - down * .5)) * DEG);
      // ears flick one at a time; whiskers and nose quiver in short runs
      for (const n of ['earN', 'earF']) if (P.has(n)) P.rot(n, dir * (14 * bump(event(t, p.earEvery, sd + (n === 'earN' ? 31 : 47), .22)) + 2 * noise(t * .7, sd + n.length)) * DEG);
      if (P.has('whiskers')) P.rot('whiskers', dir * 4 * DEG * Math.sin(TAU * p.whiskerHz * t) * (.25 + .75 * bump(event(t, 2.2, sd + 33, .9))));
      // tail: hangs and sways with the stride; streams behind in a bound; a lazy flick now and then
      const flick = bump(event(t, 4.3, sd + 9, .5));
      if (A.by.tail && A.by.tail.chain) P.bend('tail', s => dir * ((p.tailSway * Math.sin(ph - 2.2 * s) * mv + 3 * noise(t * .5, sd + 4) + 12 * p.tailFlick * flick * Math.sin(TAU * 3 * t)) * s - 14 * flex * s + p.tailWave * Math.sin(ph - TAU * s) * mv * s) * DEG);
      else if (P.has('tail')) P.rot('tail', dir * (p.tailSway * Math.sin(ph) * mv + 3 * noise(t * .5, sd + 4) + 10 * p.tailFlick * flick * Math.sin(TAU * 3 * t) - 14 * flex) * DEG);
      if (bounding) P.out = p.hopLen != null ? p.hopLen * size * p.boundHz * P.speed * wb : P.out;
    }
  };
  // Crocodilians, seen from above or from the side. The trunk bends from side to side between the limb girdles and the tail swings.
  MODELS.crocodilian = {
    behaviours: ['bask', 'walk'],
    pad: [.12, .3, .3],
    defaults: {gait: 'highwalk', strideHz: .32, duty: .78, step: .34, lift: .1, bendFore: 1, bendHind: -1, tailWave: 9, headSway: 3, yaw: 1.6, breathHz: .1, breath: .02, swing: 12, jawHz: .05},
    pose(P) {
      const p = P.p, A = P.A, dir = P.dir, t = P.t, sd = P.seed, mv = P.w('walk');
      const r = fourLegs(P, {gait: p.gait, hz: p.strideHz * P.speed, duty: p.duty, step: p.step, lift: p.lift, move: mv}), ph = TAU * r.cyc;
      // trunk yaws with the stride; tail carries a wave that grows towards the tip and runs backwards; head counter-swings
      P.rot('body', dir * p.yaw * DEG * Math.sin(ph) * mv);
      const lazy = noise(t * .12, sd + 1), b = breathe(P, 'body', p.breathHz, p.breath);
      P.bend('tail', s => dir * (p.tailWave * (.35 + .65 * s) * Math.sin(ph + Math.PI - 2.4 * s) * mv + (5 * lazy + 1.2 * Math.sin(TAU * .07 * t + sd)) * s * (1 - mv)) * DEG);
      P.swell('tail', s => 1 + .012 * b * (1 - s));
      const look = sacc(t, .12, sd + 2, 1.2);
      P.bend('head', s => dir * (-p.headSway * Math.sin(ph) * mv + 2.5 * look * (1 - mv)) * DEG * smooth(s * 1.6));
      P.bend('neck', s => dir * (-p.headSway * Math.sin(ph) * mv + 2.5 * look * (1 - mv)) * DEG * smooth(s * 1.6));
      if (P.has('jaw')) P.rot('jaw', dir * 9 * DEG * bump(event(t, 1 / p.jawHz, sd + 3, 4)));
    }
  };

  // ---------------------------------------------------------------- lizards: run in short bursts, then freeze
  MODELS.lizard = {
    behaviours: ['rest', 'dart'],
    pad: [.15, .3, .3],
    defaults: {gait: 'trot', strideHz: 9, duty: .5, step: .4, lift: .16, bendFore: 1, bendHind: -1, burst: .45, every: 2.4, wave: 10, breathHz: 1.2, breath: .02, bobHz: 4, bobEvery: 7, swing: 22},
    pose(P) {
      const p = P.p, A = P.A, dir = P.dir, t = P.t, sd = P.seed, wd = P.w('dart');
      // intermittent locomotion: a dash of `burst` seconds about every `every` seconds, still in between
      const run = smooth(bump(event(t, p.every, sd + 1, p.burst)) * 2.5) * wd;
      const r = fourLegs(P, {gait: p.gait, hz: p.strideHz * P.speed * (run > .05 ? 1 : 0), duty: p.duty, step: p.step, lift: p.lift, move: run}), ph = TAU * r.cyc;
      if (!r.legs.length) P.out = .35 * Math.max(A.W, A.H) * p.strideHz * P.speed * run;
      P.bend('tail', s => dir * (p.wave * (.3 + .7 * s) * Math.sin(ph + Math.PI - 3 * s) * run + 4 * noise(t * .25, sd + 2) * s * (1 - run)) * DEG);
      P.rot('body', dir * 2 * DEG * Math.sin(ph) * run);
      // still: quick breathing at the flanks, and now and then a run of head-bobs (the push-up display)
      breathe(P, 'body', p.breathHz, p.breath * (1 - run));
      const disp = event(t, p.bobEvery, sd + 3, 1.6), bob = disp < 0 ? 0 : Math.max(0, Math.sin(TAU * p.bobHz * disp * 1.6)) * Math.sin(Math.PI * disp) * (1 - run);
      const look = sacc(t, .5, sd + 4, .08) * (1 - run);
      const hd = s => -dir * (9 * bob + 3 * look - p.wave * .4 * Math.sin(ph) * run) * DEG * smooth(s * 1.5);
      P.bend('head', hd); P.bend('neck', hd); if (A.by.head && !A.by.head.chain) P.rot('head', hd(1));
      if (P.has('dewlap')) { P.vis('dewlap', 1, .15 + .85 * Math.min(1, bob * 1.5)); if (bob < .02) P.alpha('dewlap', 0); }
    }
  };

  // ---------------------------------------------------------------- turtles: slow walk, neck that reaches out and draws back
  MODELS.turtle = {
    behaviours: ['bask', 'walk', 'hide'],
    pad: [.25, .2, .12],
    defaults: {gait: 'walk', strideHz: .5, duty: .8, step: .3, lift: .08, bendFore: 1, bendHind: -1, reach: .12, draw: .45, lookHz: .12, breathHz: .15, swing: 16},
    pose(P) {
      const p = P.p, A = P.A, dir = P.dir, t = P.t, sd = P.seed, mv = P.w('walk'), hide = P.w('hide');
      const r = fourLegs(P, {gait: p.gait, hz: p.strideHz * P.speed, duty: p.duty, step: p.step, lift: p.lift, move: mv}), ph = TAU * r.cyc;
      P.rot('body', dir * (1.2 * Math.sin(ph) * mv + .4 * noise(t * .15, sd)) * DEG);
      P.move('body', 0, r.drop.drop);
      // neck: slides out along its own line when alert or walking, back towards the shell when hiding; the head looks about slowly
      const nk = A.by.neck;
      if (nk && nk.chain) {
        const st = nk.chain.st, a = st[0], b = st[st.length - 1], L = Math.hypot(b.x - a.x, b.y - a.y) || 1, ux = (b.x - a.x) / L, uy = (b.y - a.y) / L;
        const out = (p.reach * (.5 + .5 * noise(t * .09, sd + 1)) + .05 * Math.sin(ph) * mv) * (1 - hide) - p.draw * hide, look = sacc(t, p.lookHz, sd + 2, 1.1);
        P.shift('neck', (s, o) => { o[0] = ux * out * L * s; o[1] = uy * out * L * s; });
        P.bend('neck', s => dir * (7 * look * (1 - hide) + 2 * Math.sin(TAU * p.breathHz * t)) * DEG * smooth(s));
      }
      if (P.has('head')) P.rot('head', dir * 5 * sacc(t, p.lookHz, sd + 2, 1.1) * DEG);
      if (P.has('tail')) P.rot('tail', dir * (6 * Math.sin(ph) * mv + 3 * noise(t * .2, sd + 3)) * DEG);
    }
  };

  // ---------------------------------------------------------------- snakes: a wave of sideways bends running from head to tail
  // The rig is one chain from the head to the tail tip. The wave slides the body across its own length; the host moves the element forward.
  MODELS.snake = {
    behaviours: ['rest', 'slither'],
    pad: [.2, .2, .2],
    defaults: {waveHz: 1, waves: 1.6, amp: .035, headStill: .25, breathHz: .12, tongueHz: .3},
    pose(P) {
      const p = P.p, A = P.A, t = P.t, sd = P.seed, mv = P.w('slither'), size = Math.max(A.W, A.H);
      const cyc = P.clock('wave', p.waveHz * P.speed * (mv > .02 ? 1 : 0)), bodyName = P.has('body') ? 'body' : Object.keys(A.by)[0];
      const br = Math.sin(TAU * p.breathHz * t + sd), idle = noise(t * .2, sd + 1);
      P.shift(bodyName, (s, o, q) => {
        // sideways along the local normal; small at the head, which leads, full along the body
        const env = smooth((s + .02) / p.headStill) * (1 - .35 * smooth((s - .75) / .25)), wv = Math.sin(TAU * (cyc - p.waves * s)) * p.amp * size * env * mv + idle * .01 * size * Math.sin(Math.PI * s) * (1 - mv);
        o[0] = -q.ty * wv; o[1] = q.tx * wv;
      });
      P.swell(bodyName, s => 1 + .03 * br * Math.sin(Math.PI * clamp(s * 1.6, 0, 1)));
      // head: lifts and casts from side to side a little
      P.bend(bodyName, s => (4 * noise(t * .5, sd + 2) + 3 * Math.sin(TAU * cyc) * mv) * DEG * (1 - smooth(s / .2)));
      // without slipping, a snake moves forward as fast as the wave runs back along it (Jayne 2020)
      const st = A.by[bodyName].chain; P.out = st ? st.len / p.waves * p.waveHz * P.speed * mv : 0;
    }
  };

  // ---------------------------------------------------------------- perched birds: small quick head turns, tail flicks, feathers settling
  MODELS.percher = {
    behaviours: ['perch', 'alert', 'hop', 'peck'],
    pad: [.2, .3, .15],
    defaults: {lookHz: 1.1, lookDur: .09, headTurn: 11, flickEvery: 3.2, flick: 16, breathHz: 1, breath: .012, wingFan: 2.5, neckSway: 6, bobEvery: 5,
      hopHz: 3.5, hopBout: 2.2, hopShare: .55, hopHeight: .1, hopLen: .45, peckAngle: 40, peckEvery: 2, pecks: 3, wingFlick: 13, wingEvery: 4.5},
    pose(P) {
      const p = P.p, A = P.A, dir = P.dir, t = P.t, sd = P.seed, al = P.w('alert'), whop = P.w('hop'), wpk = P.w('peck'), size = Math.max(A.W, A.H);
      breathe(P, 'body', p.breathHz, p.breath);
      // ground birds: hops come in short runs with a pause between; each hop is a low arc with the legs tucked
      const bt = fract(t / p.hopBout + hash(sd + 2)), hopping = smooth(bt / .06) * (1 - smooth((bt - p.hopShare) / .06)) * whop, hc = P.clock('hop', p.hopHz * P.speed * (hopping > .05 ? 1 : 0));
      const arc = Math.abs(Math.sin(Math.PI * hc)) * hopping;
      P.out = p.hopLen * size * p.hopHz * P.speed * hopping;
      // pecking: the whole bird tips forward from the legs so the bill meets the ground, a few quick jabs, then up to look round
      const pe = event(t, p.peckEvery, sd + 9, p.pecks * .26), jab = pe < 0 ? 0 : Math.pow(Math.abs(Math.sin(Math.PI * p.pecks * pe)), 1.5) * wpk, tip = (pe < 0 ? 0 : smooth(Math.sin(Math.PI * pe) * 3) * .45 + .55 * jab) * wpk;
      P.rot('body', dir * (p.peckAngle * tip - 6 * arc) * DEG);
      P.move('body', 0, -p.hopHeight * size * arc);
      if (P.has('legs')) { P.rot('legs', -dir * (p.peckAngle * tip + 28 * arc) * DEG); P.lin('legs', 1, 0, 0, 1 - .3 * arc); }
      // a quick lift of the folded wing now and then, more often when alert or hopping
      if (P.has('wing')) { const wf = event(t, p.wingEvery / (1 + al + whop), sd + 10, .24); P.rot('wing', -dir * p.wingFlick * DEG * (wf < 0 ? 0 : Math.sin(Math.PI * wf) * Math.abs(Math.cos(TAU * wf)))); }
      // head: holds, then snaps to a new angle. Squeezing it along the bill line reads as a turn towards or away from the viewer.
      const rate = p.lookHz * (1 + al), look = sacc(t, rate, sd + 1, p.lookDur) * (1 - tip) - 1.2 * tip, turn = sacc(t, rate * .7, sd + 2, p.lookDur);
      const hd = A.by.head;
      if (hd && hd.chain) P.bend('head', s => dir * p.headTurn * look * DEG * smooth(s));
      else if (hd) { P.rot('head', dir * p.headTurn * look * DEG); const bx = hd.d.bill ? hd.d.bill[0] - hd.pivot[0] : dir, by = hd.d.bill ? hd.d.bill[1] - hd.pivot[1] : 0, bl = Math.hypot(bx, by) || 1; P.squash('head', bx / bl, by / bl, 1 - .1 * Math.max(0, turn), 0); }
      P.bend('neck', s => dir * (p.neckSway * noise(t * .35, sd + 3) + p.headTurn * .5 * look) * DEG * smooth(s));
      // tail: a quick dip and return now and then, and a slow balance sway
      const fl = event(t, p.flickEvery / (1 + al), sd + 4, .28), flick = fl < 0 ? 0 : Math.sin(Math.PI * fl) * Math.cos(TAU * fl * 1.5);
      const tl = A.by.tail, tailA = dir * (p.flick * flick + 2 * noise(t * .6, sd + 5)) * DEG;
      if (tl && tl.chain) P.bend('tail', s => tailA * s); else if (tl) P.rot('tail', tailA);
      // whole bird: a small bob when the tail flicks; settles between
      const bob = bump(event(t, p.bobEvery, sd + 6, .35)) * (1 - whop) * (1 - wpk);
      P.move('body', 0, .012 * size * bob); P.rot('body', dir * (-1.5 * bob + .5 * noise(t * .3, sd + 7)) * DEG);
      // spread wings (anhingas and cormorants drying): the wings ease in and out and shiver now and then
      const shiver = bump(event(t, 6.5, sd + 8, 1.1));
      for (const n of ['wingL', 'wingR']) { const w = A.by[n]; if (!w) continue; const sg = n === 'wingL' ? 1 : -1, a = (p.wingFan * Math.sin(TAU * .16 * t + sd) + 1.5 * shiver * Math.sin(TAU * 7 * t)) * DEG * sg; if (w.chain) P.bend(n, s => a * (.4 + .6 * s)); else P.rot(n, a); }
    }
  };

  // ---------------------------------------------------------------- anything else: breathing, a slow sway of the tail end, small looks of the head end
  MODELS.generic = {
    behaviours: ['idle', 'move'],
    pad: [.15, .15, .15],
    defaults: {breathHz: .4, breath: .014, sway: 4, lookHz: .3, waveHz: 1.2, wave: 6},
    pose(P) {
      const p = P.p, dir = P.dir, t = P.t, sd = P.seed, mv = P.w('move'), ph = TAU * P.clock('wave', p.waveHz * P.speed * (mv > .02 ? 1 : 0));
      breathe(P, 'body', p.breathHz, p.breath);
      const tl = P.A.by.tail, hd = P.A.by.head, look = sacc(t, p.lookHz, sd + 1, .3);
      const ta = s => dir * (p.sway * noise(t * .3, sd) + p.wave * Math.sin(ph - 2.5 * s) * mv) * DEG * s, ha = s => dir * (3 * look - p.wave * .4 * Math.sin(ph) * mv) * DEG * s;
      if (tl && tl.chain) P.bend('tail', ta); else if (tl) P.rot('tail', ta(1));
      if (hd && hd.chain) P.bend('head', ha); else if (hd) P.rot('head', ha(1));
    }
  };

  // ================================================================ a first-guess rig from the alpha mask
  // meta: {pose, faces} as in assets/wildlife/manifest.json, optional kind: 'bird' | 'butterfly' | 'dragonfly' | 'reptile' | 'snake' | 'mammal',
  // optional id, image (path to store in the rig) and metres. Needs to read pixels, so the picture must be same-origin and the page served
  // over http(s): a page opened from disk cannot. The result is a starting point to correct by hand, not a finished rig.
  function autoRig(img, meta) {
    meta = meta || {};
    const W = img.naturalWidth || img.width, H = img.naturalHeight || img.height, S = Math.min(1, 220 / Math.max(W, H)), w = Math.max(2, Math.round(W * S)), h = Math.max(2, Math.round(H * S));
    const c = newCanvas(w, h), g = c.getContext('2d'); g.drawImage(img, 0, 0, w, h);
    let px; try { px = g.getImageData(0, 0, w, h).data; } catch (e) { throw Error('CreatureMotion.autoRig has to read the picture, and the browser forbids that for a page opened from disk or a cross-origin image. Serve the page over http(s) or write the rig by hand.'); }
    const on = (x, y) => x >= 0 && y >= 0 && x < w && y < h && px[(y * w + x) * 4 + 3] > 96, up = v => Math.round(v / S);
    let n = 0, mx = 0, my = 0, x0 = w, x1 = 0, y0 = h, y1 = 0;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (on(x, y)) { n++; mx += x; my += y; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    const rig = {id: meta.id || 'auto', size: [W, H], faces: meta.faces || 'front', model: 'generic', metres: meta.metres || 1, auto: true, notes: 'First guess by CreatureMotion.autoRig. Check every part with the mesh overlay before use.', parts: {body: {}}};
    if (meta.image) rig.image = meta.image;
    if (!n) return rig;
    mx /= n; my /= n;
    // principal axis of the silhouette
    let sxx = 0, syy = 0, sxy = 0;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (on(x, y)) { sxx += (x - mx) * (x - mx); syy += (y - my) * (y - my); sxy += (x - mx) * (y - my); }
    const th = .5 * Math.atan2(2 * sxy, sxx - syy), ex = Math.cos(th), ey = Math.sin(th);
    const lam = (a, b) => (sxx * a * a + 2 * sxy * a * b + syy * b * b) / n, long = Math.sqrt(lam(ex, ey) / Math.max(1e-6, lam(-ey, ex)));
    const right = meta.faces !== 'left', kind = meta.kind || '', pose = meta.pose || '';
    rig.parts.body = {pivot: [up(mx), up(my)]};
    // extents of the silhouette along a direction, in bins across it
    const span = (ax, ay) => { let lo = 1e9, hi = -1e9; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (on(x, y)) { const u = (x - mx) * ax + (y - my) * ay; if (u < lo) lo = u; if (u > hi) hi = u; } return [lo, hi]; };
    const pt = (u, v, ax, ay) => [up(mx + u * ax - v * ay), up(my + u * ay + v * ax)];

    if (pose === 'flying' || kind === 'butterfly' && meta.faces === 'front' || kind === 'dragonfly') {
      // wings spread, seen from above or below: the long axis is the wingspan, the body lies across it through the middle
      const [u0, u1] = span(ex, ey), [v0, v1] = span(-ey, ex), b = .055 * (u1 - u0), m = 4;
      // which end of the body is the head? Unknown from the outline alone: take the end nearer the top of the picture.
      const headUp = -ey * -1 > 0 ? 1 : -1, hv = ex > 0 ? v0 : v1, tv = ex > 0 ? v1 : v0;
      rig.axis = [pt(0, ex > 0 ? v0 : v1, ex, ey), pt(0, ex > 0 ? v1 : v0, ex, ey)];
      if (rig.axis[0][1] > rig.axis[1][1]) rig.axis.reverse();
      const wing = sgn => { const a = sgn * b, e = sgn > 0 ? u1 + m : u0 - m; return [pt(a, v0 - m, ex, ey), pt(e, v0 - m, ex, ey), pt(e, v1 + m, ex, ey), pt(a, v1 + m, ex, ey)]; };
      const tipOf = sgn => { let best = null, bu = -1; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (on(x, y)) { const u = ((x - mx) * ex + (y - my) * ey) * sgn; if (u > bu) { bu = u; best = [up(x), up(y)]; } } return best; };
      const insect = kind === 'butterfly' || kind === 'dragonfly';
      rig.model = insect ? kind : 'flyer'; rig.params = {view: insect ? 'top' : 'below'}; rig.behaviours = insect ? (kind === 'butterfly' ? ['flutter', 'glide', 'rest'] : ['hover', 'dart', 'perch']) : ['soar', 'flap'];
      for (const sgn of [-1, 1]) {
        const name = (sgn * ex < 0 || (ex === 0 && sgn < 0)) ? 'wingL' : 'wingR', poly = wing(sgn), root = pt(sgn * b, 0, ex, ey), tip = tipOf(sgn);
        rig.parts[name] = insect ? {z: -1, pivot: [up(mx), up(my)], poly} : {z: -1, chain: [root, [(root[0] + tip[0]) / 2, (root[1] + tip[1]) / 2], tip], segments: 8, poly};
      }
      rig.notes += ' Guessed as wings spread about a body through the middle; the head end is assumed to be the upper one. A bird photographed side-on in flight will be wrong.';
      return rig;
    }

    // rows: how much of each row is animal, and in how many pieces
    const rows = [];
    for (let y = 0; y < h; y++) { const runs = []; let s = -1; for (let x = 0; x <= w; x++) { const o = on(x, y); if (o && s < 0) s = x; if (!o && s >= 0) { runs.push([s, x - 1]); s = -1; } } rows.push(runs); }
    const widthOf = r => r.reduce((a, q) => a + q[1] - q[0] + 1, 0), maxW = Math.max.apply(null, rows.map(widthOf));
    if ((pose === 'standing' || kind === 'bird' || kind === 'mammal') && meta.faces !== 'front' && (!kind || kind === 'bird' || kind === 'mammal')) {
      // legs: thin rows at the bottom of a side view. Walk up from just above the feet until the body begins.
      const thin = kind === 'mammal' ? .5 : .24;   // four legs side by side take up more of a row than two
      let yb = y1 - Math.round(.05 * (y1 - y0)), yt = yb; while (yt > y0 && widthOf(rows[yt]) < thin * maxW && widthOf(rows[yt]) > 0) yt--;
      const zone = yb - yt;
      if (y1 - yt > .13 * (y1 - y0)) {
        let mid = rows[Math.round(yt + zone * .45)].slice(0, kind === 'mammal' ? 4 : 2); if (!right) mid = mid.slice().reverse();   // head side first
        const legs = mid, four = kind === 'mammal', legName = four ? (legs.length >= 4 ? ['legFN', 'legFF', 'legHN', 'legHF'] : legs.length === 3 ? ['legFN', 'legHN', 'legHF'] : ['legFN', 'legHN']) : ['legN', 'legF'];
        const track = (leg) => { // follow one leg up and down from the middle row
          const pts = []; let cx = (leg[0] + leg[1]) / 2, half = 0, cnt = 0;
          for (let y = yt + 1; y <= y1; y++) { let best = null, bd = 1e9; for (const q of rows[y]) { const m2 = (q[0] + q[1]) / 2, d = Math.abs(m2 - cx); if (d < bd) { bd = d; best = q; } } if (!best || bd > .08 * w + 4) continue; if (y <= yb) { half += (best[1] - best[0] + 1) / 2; cnt++; } pts.push([(best[0] + best[1]) / 2, y]); if (y > yt + zone * .45) cx = (best[0] + best[1]) / 2; }
          return {pts, half: cnt ? half / cnt : 3};
        };
        legs.forEach((leg, i) => {
          const t = track(leg), p = t.pts; if (p.length < 6) return;
          const a = p[0], e = p[p.length - 1]; let k = p[Math.floor(p.length / 2)], kd = 0;
          for (const q of p) { const d = Math.abs((q[0] - a[0]) * (e[1] - a[1]) - (q[1] - a[1]) * (e[0] - a[0])) / (Math.hypot(e[0] - a[0], e[1] - a[1]) || 1); if (d > kd && q[1] > a[1] + 3 && q[1] < e[1] - 3) { kd = d; k = q; } }
          rig.parts[legName[i]] = {z: -1 - i, leg: true, chain: [[up(a[0]), up(a[1])], [up(k[0]), up(k[1])], [up(e[0]), up(e[1])]], width: Math.max(4, up(t.half) + 4)};
        });
        if (rig.parts.legN || rig.parts.legFN) { rig.model = four ? 'quadruped' : 'wader'; rig.behaviours = ['stand', 'walk']; rig.ground = up(y1); }
      }
    }
    // head: the part that sticks out furthest the way the animal faces, in the upper half
    if ((meta.faces === 'left' || meta.faces === 'right') && (!kind || kind === 'bird' || kind === 'mammal')) {
      let hx = right ? -1 : 1e9, hy = my;
      for (let y = y0; y <= y1; y++) for (const q of rows[y]) { const x = right ? q[1] : q[0]; if (right ? x > hx : x < hx) { hx = x; hy = y; } }
      const hw = .2 * (x1 - x0), hh = .16 * (y1 - y0), bx = right ? hx - hw : hx + hw;
      const crawler = long >= 3 && (kind === 'reptile' || kind === 'snake' || pose !== 'perched' && pose !== 'standing');
      if (!crawler) {
        rig.parts.head = {pivot: [up(bx), up(hy)], overlap: Math.round(up(hh) * .9), poly: [[up(bx), up(hy - hh)], [up(right ? hx + 3 : hx - 3), up(hy - hh)], [up(right ? hx + 3 : hx - 3), up(hy + hh)], [up(bx), up(hy + hh)]]};
        if (rig.model === 'generic') { rig.model = 'percher'; rig.behaviours = ['perch', 'alert']; rig.parts.head.bill = [up(hx), up(hy)]; }
      }
    }
    if (rig.model === 'generic' && long >= 3 && (kind === 'reptile' || kind === 'snake' || pose !== 'perched' && pose !== 'standing')) {
      // long body: a spine through the middle of slices taken across the long axis, head end and tail end as two chains
      const [u0, u1] = span(ex, ey), K = 12, cen = [];
      for (let k = 0; k < K; k++) { const a = u0 + (u1 - u0) * k / K, b2 = u0 + (u1 - u0) * (k + 1) / K; let sx = 0, sy = 0, c2 = 0, lo = 1e9, hi = -1e9; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (on(x, y)) { const u = (x - mx) * ex + (y - my) * ey; if (u >= a && u < b2) { sx += x; sy += y; c2++; const v = -(x - mx) * ey + (y - my) * ex; if (v < lo) lo = v; if (v > hi) hi = v; } } if (c2) cen.push({x: sx / c2, y: sy / c2, hw: (hi - lo) / 2, u: (a + b2) / 2}); }
      if (cen.length >= 6) {
        const headAtEnd = right ? ex > 0 : ex < 0; if (!headAtEnd) cen.reverse();   // cen now runs tail to head
        const L = cen.length, mk = (from, to) => { const list = []; const st = from < to ? 1 : -1; for (let i = from; i !== to + st; i += st) list.push(cen[i]); return {chain: list.map(q => [up(q.x), up(q.y)]), width: list.map(q => up(q.hw) + 5)}; };
        if (kind === 'snake') { rig.model = 'snake'; rig.behaviours = ['rest', 'slither']; const all = mk(L - 1, 0); rig.parts = {body: {chain: all.chain, width: all.width, segments: 40}}; }
        else { const i0 = Math.floor(L * .45), i1 = Math.floor(L * .72); rig.parts.tail = mk(i0, 0); rig.parts.head = mk(i1, L - 1); if (kind === 'reptile') { rig.model = 'crocodilian'; rig.behaviours = ['bask', 'walk']; } }
        rig.notes += ' Guessed as a long body with a spine through its middle.';
      }
    }
    return rig;
  }

  // ================================================================ public
  function create(o) { return new Creature(o || {}); }
  return {create, define, autoRig, rigs: RIGS, models: MODELS, lights: LIGHTS, version: '0.1', util: {noise, sacc, event, bump, smooth, hash}};
})();
