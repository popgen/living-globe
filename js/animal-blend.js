// Match overlaid animals to the ground: contact shadow, small light gradient, ground-color bounce.
// Corrections stay small so the photo still looks like the animal.

function blendCanvas(src, ground, fadeBottom) {
  const c = document.createElement('canvas');
  c.width = src.width; c.height = src.height;
  const x = c.getContext('2d');
  x.drawImage(src, 0, 0);
  const g = ground || [90, 110, 70];
  const light = x.createLinearGradient(0, 0, 0, c.height);
  light.addColorStop(0, 'rgba(255,246,230,0.10)');
  light.addColorStop(0.55, 'rgba(0,0,0,0)');
  light.addColorStop(1, 'rgba(' + g[0] + ',' + g[1] + ',' + g[2] + ',0.16)');
  x.globalCompositeOperation = 'source-atop';
  x.fillStyle = light;
  x.fillRect(0, 0, c.width, c.height);
  const feet = x.createLinearGradient(0, c.height * 0.78, 0, c.height);
  feet.addColorStop(0, 'rgba(0,0,0,0)');
  feet.addColorStop(1, 'rgba(18,14,8,0.20)');
  x.fillStyle = feet;
  x.fillRect(0, 0, c.width, c.height);
  if (fadeBottom) {
    x.globalCompositeOperation = 'destination-in';
    const fade = x.createLinearGradient(0, c.height * 0.72, 0, c.height);
    fade.addColorStop(0, 'rgba(0,0,0,1)');
    fade.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = fade;
    x.fillRect(0, 0, c.width, c.height);
  }
  x.globalCompositeOperation = 'source-over';
  return c;
}

function contactShadowMesh(T, radius) {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const x = c.getContext('2d');
  const g = x.createRadialGradient(32, 34, 2, 32, 32, 30);
  g.addColorStop(0, 'rgba(18,14,8,0.62)');
  g.addColorStop(0.55, 'rgba(18,14,8,0.28)');
  g.addColorStop(1, 'rgba(18,14,8,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  const tex = new T.CanvasTexture(c);
  const mesh = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({map: tex, transparent: true, depthWrite: false}));
  mesh.rotation.x = -Math.PI / 2;
  mesh.scale.set(radius * 1.8, radius * 1.15, 1);
  mesh.renderOrder = 4;
  return mesh;
}

function samplePanoGround(x, y) {
  try {
    const canvas = document.querySelector('#svpano canvas');
    if (!canvas || !canvas.clientWidth) return null;
    const sx = canvas.width / canvas.clientWidth, sy = canvas.height / canvas.clientHeight;
    const px = Math.max(0, Math.min(canvas.width - 1, (x * sx) | 0));
    const py = Math.max(0, Math.min(canvas.height - 1, ((y + 8) * sy) | 0));
    const ctx = canvas.getContext('2d', {willReadFrequently: true});
    if (ctx) {
      const d = ctx.getImageData(px, py, 1, 1).data;
      return [d[0], d[1], d[2]];
    }
    const gl = canvas.getContext('webgl') || canvas.getContext('webgl2');
    if (!gl) return null;
    const d = new Uint8Array(4);
    gl.readPixels(px, canvas.height - 1 - py, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, d);
    if (!d[0] && !d[1] && !d[2]) return null;
    return [d[0], d[1], d[2]];
  } catch (e) { return null; }
}

if (typeof window !== 'undefined') {
  window.blendCanvas = blendCanvas;
  window.contactShadowMesh = contactShadowMesh;
  window.samplePanoGround = samplePanoGround;
}
