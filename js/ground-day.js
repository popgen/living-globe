// Minecraft-style day and night for the drawn Stand here view only.
// Classic script. The satellite globe and the 360 photo walk stay unchanged.

function createDayCycle(opts) {
  const T = opts.T, scene = opts.scene, dome = opts.dome, sun = opts.sun, hemi = opts.hemi;
  const sky = opts.sky, fog = opts.fog, panorama = opts.panorama || null;
  const CYCLE = 480;
  let time = 0.32;

  const sunMesh = new T.Mesh(new T.SphereGeometry(16, 14, 10), new T.MeshBasicMaterial({color: 0xfff2b0, fog: false, depthWrite: false}));
  const moonMesh = new T.Mesh(new T.SphereGeometry(11, 14, 10), new T.MeshBasicMaterial({color: 0xe4ecf6, fog: false, depthWrite: false}));
  scene.add(sunMesh); scene.add(moonMesh);

  const starPos = new Float32Array(520 * 3);
  for (let i = 0; i < 520; i++) {
    const a = Math.random() * 6.283, y = Math.random() * 0.92 + 0.04, r = Math.sqrt(Math.max(0, 1 - y * y));
    starPos[i * 3] = Math.cos(a) * r * 7800;
    starPos[i * 3 + 1] = y * 7800;
    starPos[i * 3 + 2] = Math.sin(a) * r * 7800;
  }
  const starGeo = new T.BufferGeometry();
  starGeo.setAttribute('position', new T.BufferAttribute(starPos, 3));
  const stars = new T.Points(starGeo, new T.PointsMaterial({color: 0xf4f7ff, size: 1.8, sizeAttenuation: false, fog: false, transparent: true, opacity: 0, depthWrite: false}));
  scene.add(stars);

  const moonLight = new T.DirectionalLight(0xb9c7e6, 0);
  scene.add(moonLight);

  const clock = document.createElement('button');
  clock.id = 'gtime';
  clock.className = 'pill';
  clock.type = 'button';
  clock.title = 'Skip ahead three hours';
  clock.onclick = () => { time = (time + 0.125) % 1; paintClock(); };
  (opts.root || document.getElementById('ground')).append(clock);

  const dayLo = new T.Color(0xd4e6f3), dayHi = new T.Color(0x3f7fc9);
  const duskLo = new T.Color(0xf0a060), duskHi = new T.Color(0x3a4a78);
  const nightLo = new T.Color(0x0c1424), nightHi = new T.Color(0x050814);
  const tmp = new T.Color(), tmp2 = new T.Color();

  function sunElev() {
    const a = (time - 0.25) * Math.PI * 2;
    return Math.sin(a);
  }
  function label() {
    const elev = sunElev();
    if (elev > 0.18) return time < 0.5 ? 'Morning' : 'Afternoon';
    if (elev > -0.08) return time < 0.5 ? 'Sunrise' : 'Sunset';
    return 'Night';
  }
  function paintClock() {
    const mins = Math.floor(time * 24 * 60) % (24 * 60);
    const hh = String(Math.floor(mins / 60)).padStart(2, '0');
    const mm = String(mins % 60).padStart(2, '0');
    clock.textContent = label() + ' · ' + hh + ':' + mm;
    clock.dataset.phase = label();
    clock.dataset.time = time.toFixed(3);
  }
  function mixSky(elev) {
    if (elev > 0.22) return {lo: dayLo, hi: dayHi, dusk: 0};
    if (elev > -0.12) {
      const dusk = 1 - Math.abs(elev - 0.05) / 0.34;
      return {lo: tmp.copy(nightLo).lerp(duskLo, Math.max(0, dusk)), hi: tmp2.copy(nightHi).lerp(duskHi, Math.max(0, dusk)), dusk: Math.max(0, dusk)};
    }
    return {lo: nightLo, hi: nightHi, dusk: 0};
  }
  function paintDome(lo, hi) {
    const col = dome.geometry.attributes.color;
    if (!col) return;
    const p = dome.geometry.attributes.position, c = new T.Color();
    for (let i = 0; i < p.count; i++) {
      const t = Math.pow(Math.max(0, p.getY(i) / 8500), 0.55);
      c.copy(lo).lerp(hi, t);
      col.setXYZ(i, c.r, c.g, c.b);
    }
    col.needsUpdate = true;
  }
  function apply(cam) {
    const elev = sunElev();
    const dayAmt = Math.max(0, Math.min(1, (elev + 0.05) / 0.35));
    const a = (time - 0.25) * Math.PI * 2;
    const sx = Math.cos(a), sy = Math.sin(a), sz = 0.18;
    const cx = cam.position.x, cy = cam.position.y, cz = cam.position.z;
    sun.position.set(cx + sx * 220, cy + sy * 220, cz + sz * 220);
    sun.intensity = Math.max(0.02, elev) * 2.5;
    sun.color.setRGB(1, 0.92 - Math.max(0, 0.25 - elev) * 0.5, 0.78 - Math.max(0, 0.2 - elev) * 0.4);
    moonLight.position.set(cx - sx * 180, cy + Math.max(0.15, -sy) * 160, cz - sz * 180);
    moonLight.intensity = elev < 0.05 ? 0.85 * (1 - dayAmt) : 0;
    hemi.intensity = 0.95 + dayAmt * 0.95;
    hemi.color.set(dayAmt > 0.4 ? 0xdfeeff : 0x8ea0c4);
    hemi.groundColor.set(dayAmt > 0.4 ? 0x6b7a52 : 0x1a2230);

    sunMesh.position.set(cx + sx * 420, cy + sy * 420, cz + sz * 420);
    moonMesh.position.set(cx - sx * 420, cy - sy * 420, cz - sz * 420);
    sunMesh.visible = elev > -0.08;
    moonMesh.visible = elev < 0.18;
    stars.position.set(cx, cy, cz);
    stars.material.opacity = Math.max(0, 1 - dayAmt * 1.15);

    const skyMix = mixSky(elev);
    paintDome(skyMix.lo, skyMix.hi);
    if (panorama) {
      const usePhoto = dayAmt > 0.62;
      if (usePhoto && dome.material.map !== panorama) {
        dome.material.map = panorama;
        dome.material.vertexColors = false;
        dome.material.needsUpdate = true;
      } else if (!usePhoto && dome.material.map) {
        dome.material.map = null;
        dome.material.vertexColors = true;
        dome.material.needsUpdate = true;
      }
    } else {
      dome.material.vertexColors = true;
      dome.material.map = null;
    }
    sky.copy(skyMix.lo).lerp(skyMix.hi, 0.35);
    if (fog) fog.color.copy(sky);
    if (opts.exposure) opts.exposure(0.98 + dayAmt * 0.12);
    paintClock();
  }

  paintClock();
  return {
    frame(dt, cam) { time = (time + dt / CYCLE) % 1; apply(cam); },
    apply,
    skip() { time = (time + 0.125) % 1; },
    get time() { return time; },
    get phase() { return label(); },
    dispose() {
      clock.remove();
      scene.remove(sunMesh); scene.remove(moonMesh); scene.remove(stars); scene.remove(moonLight);
      sunMesh.geometry.dispose(); sunMesh.material.dispose();
      moonMesh.geometry.dispose(); moonMesh.material.dispose();
      starGeo.dispose(); stars.material.dispose();
    }
  };
}
