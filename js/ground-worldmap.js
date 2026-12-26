// Compact world map for the drawn Stand here view.
// Shows the continent, a position pin, and the direction the camera is facing.

function groundLocalToLatLng(x, z, geo) {
  const px = (x / geo.size + 0.5) * (geo.S - 1);
  const py = (z / geo.size + 0.5) * (geo.S - 1);
  const fx = geo.tx + px / 256;
  const fy = geo.ty + py / 256;
  const lng = fx / geo.n * 360 - 180;
  const lat = Math.atan(Math.sinh(Math.PI * (1 - 2 * fy / geo.n))) * 180 / Math.PI;
  return {lat, lng};
}

function groundHeadingDeg(yaw) {
  let deg = (-yaw * 180 / Math.PI) % 360;
  if (deg < 0) deg += 360;
  return deg === 0 ? 0 : deg;
}

// Coarse continent rings, longitude then latitude. Enough to recognize the landmass under the pin.
const WORLD_LAND = [
  [[-168,66],[-140,70],[-105,73],[-80,73],[-62,60],[-56,52],[-67,45],[-70,42],[-76,35],[-81,25],[-97,18],[-105,22],[-110,24],[-117,32],[-124,40],[-125,49],[-135,57],[-153,58],[-165,60],[-168,66]],
  [[-92,15],[-83,9],[-77,8],[-81, -5],[-80,-15],[-75,-15],[-70,-18],[-71,-30],[-73,-42],[-68,-55],[-65,-55],[-68,-46],[-62,-40],[-58,-38],[-48,-28],[-35,-8],[-35,-5],[-50,2],[-60,8],[-70,12],[-77,8],[-80,9],[-92,15]],
  [[-10,36],[0,36],[10,38],[20,32],[32,31],[35,28],[43,12],[51,12],[43,-1],[40,-10],[35,-20],[32,-26],[20,-35],[18,-34],[12,-18],[9,-1],[9,4],[-5,5],[-16,12],[-17,21],[-10,30],[-6,35],[-10,36]],
  [[-10,36],[-9,43],[-8,44],[0,43],[3,42],[10,44],[12,42],[16,41],[20,40],[28,41],[30,46],[28,60],[24,66],[12,66],[5,62],[5,58],[-5,50],[-10,52],[-10,36]],
  [[28,41],[40,45],[50,45],[60,55],[70,55],[80,70],[100,76],[140,72],[160,68],[170,66],[180,65],[180,60],[160,55],[142,47],[135,35],[128,35],[122,30],[110,20],[105,10],[100,8],[98,16],[92,21],[80,15],[77,8],[72,20],[68,24],[60,25],[56,27],[48,30],[44,38],[36,36],[28,41]],
  [[114,-22],[122,-18],[130,-12],[136,-12],[142,-11],[145,-15],[150,-22],[153,-28],[150,-35],[145,-38],[140,-38],[130,-32],[120,-34],[114,-28],[114,-22]],
  [[-45,60],[-30,68],[-20,70],[-22,76],[-40,83],[-60,82],[-68,76],[-55,70],[-45,60]]
];

function createGroundWorldMap(opts) {
  const root = opts.root || document.getElementById('ground');
  const box = document.createElement('div');
  box.id = 'gworldmap';
  box.setAttribute('aria-label', 'World map showing where you are standing');
  const canvas = document.createElement('canvas');
  canvas.width = 148;
  canvas.height = 148;
  const label = document.createElement('div');
  label.className = 'where';
  box.append(canvas, label);
  root.append(box);

  let collapsed = false;
  box.onclick = () => {
    collapsed = !collapsed;
    box.classList.toggle('shut', collapsed);
    box.setAttribute('aria-expanded', collapsed ? 'false' : 'true');
  };
  box.setAttribute('aria-expanded', 'true');

  const ctx = canvas.getContext('2d');
  function project(lng, lat, w, h) {
    return [(lng + 180) / 360 * w, (90 - lat) / 180 * h];
  }
  function drawLand(w, h) {
    ctx.fillStyle = '#163044';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#3f6d45';
    ctx.strokeStyle = '#d5e6c8';
    ctx.lineWidth = 0.6;
    for (const ring of WORLD_LAND) {
      ctx.beginPath();
      ring.forEach((pt, i) => {
        const [x, y] = project(pt[0], pt[1], w, h);
        if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y);
      });
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }
  }

  let last = '';
  function frame() {
    if (!opts.P || box.hidden) return;
    const here = groundLocalToLatLng(opts.P.x, opts.P.z, opts.geo);
    const heading = groundHeadingDeg(opts.P.yaw || 0);
    const key = here.lat.toFixed(4) + ',' + here.lng.toFixed(4) + ',' + heading.toFixed(1) + ',' + collapsed;
    if (key === last) return;
    last = key;
    canvas.dataset.lat = here.lat.toFixed(5);
    canvas.dataset.lng = here.lng.toFixed(5);
    canvas.dataset.heading = heading.toFixed(2);
    label.textContent = here.lat.toFixed(2) + '°, ' + here.lng.toFixed(2) + '°';
    if (collapsed || !ctx) return;
    const w = canvas.width, h = canvas.height;
    drawLand(w, h);
    const [x, y] = project(here.lng, here.lat, w, h);
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(heading * Math.PI / 180);
    ctx.beginPath();
    ctx.moveTo(0, -16);
    ctx.lineTo(7, 6);
    ctx.lineTo(0, 2);
    ctx.lineTo(-7, 6);
    ctx.closePath();
    ctx.fillStyle = '#ffe08a';
    ctx.fill();
    ctx.lineWidth = 1;
    ctx.strokeStyle = '#3a2a08';
    ctx.stroke();
    ctx.restore();
    ctx.beginPath();
    ctx.arc(x, y, 3.4, 0, Math.PI * 2);
    ctx.fillStyle = '#fff';
    ctx.fill();
    ctx.lineWidth = 1.6;
    ctx.strokeStyle = '#c2412d';
    ctx.stroke();
  }

  box.hidden = false;
  return {
    frame,
    canvas,
    box,
    dispose() {
      box.remove();
    }
  };
}
