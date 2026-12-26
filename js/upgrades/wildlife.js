// Opt-in wildlife motion for ground-view critter sprites. Classic script, Three.js r160.
// Critter records from enterGround: {sp, it, mode, hx, hz, lift, ph, r, sz}
// modes: fly, buzz, roam, swim, still. Startle already exists in the frame loop; this strengthens it.

function enhanceWildlife(THREE, critters, scene) {
  const T = THREE || window.THREE;
  const list = critters || [];
  for (const c of list) {
    if (!c || !c.sp) continue;
    c.userData = c.userData || {};
    c.baseScale = c.sz || (c.sp.scale && c.sp.scale.x) || 1;
    c.startle = 0;
    c.wing = 0;
    if (c.sp.material) {
      c.sp.material.transparent = true;
      c.sp.material.depthWrite = false;
    }
  }
  if (scene) scene.userData = scene.userData || {};

  function updateCritter(c, t, dt, camPos) {
    if (!c || !c.sp) return;
    const px = camPos ? camPos.x : 0, pz = camPos ? camPos.z : 0;
    const dx = c.hx - px, dz = c.hz - pz, d = Math.hypot(dx, dz);

    if ((c.mode === 'fly' || c.mode === 'roam' || c.mode === 'buzz') && d < 7.5) {
      c.startle = Math.min(1, (c.startle || 0) + dt * 2.4);
      if (!c.flee) {
        const a = Math.atan2(dz, dx) + (Math.random() - 0.5) * 0.8;
        c.flee = [c.hx + Math.cos(a) * (22 + c.startle * 16), c.hz + Math.sin(a) * (22 + c.startle * 16)];
      }
    } else {
      c.startle = Math.max(0, (c.startle || 0) - dt * 0.45);
    }

    if (c.flee) {
      const ex = c.flee[0] - c.hx, ez = c.flee[1] - c.hz, e = Math.hypot(ex, ez);
      const st = (10 + c.startle * 12) * dt;
      if (e < st) c.flee = null;
      else { c.hx += ex / e * st; c.hz += ez / e * st; }
    }

    let x = c.hx, z = c.hz, y = c.lift;
    const ph = c.ph || 0, r = c.r || 1;
    if (c.mode === 'fly') {
      const flap = t * (1.6 + c.startle) + ph;
      x += Math.cos(flap * 0.35) * r * (1.05 + 0.15 * Math.sin(t * 0.7 + ph));
      z += Math.sin(flap * 0.35) * r;
      y += Math.sin(t * 1.7 + ph) * (0.9 + c.startle * 0.6);
      c.sp.material.rotation = Math.sin(flap) * 0.18;
    } else if (c.mode === 'buzz') {
      c.wing = 0.5 + 0.5 * Math.sin(t * 28 + ph);
      x += Math.sin(t * 2.6 + ph) * 0.9 + Math.sin(t * 7.1 + ph) * 0.18;
      z += Math.cos(t * 2.2 + ph) * 0.9;
      y += Math.sin(t * 6.2 + ph) * 0.22;
      const pulse = 1 + (c.wing - 0.5) * 0.22;
      c.sp.scale.set(c.baseScale * pulse, c.baseScale * (2 - pulse), 1);
    } else if (c.mode === 'roam') {
      const gait = t * 0.18 + ph;
      x += Math.cos(gait) * r + Math.sin(t * 1.4 + ph) * 0.08;
      z += Math.sin(gait) * r;
      y += Math.abs(Math.sin(t * 3.2 + ph)) * 0.06;
    } else if (c.mode === 'swim') {
      x += Math.cos(t * 0.34 + ph) * r;
      z += Math.sin(t * 0.34 + ph) * r;
      y += Math.sin(t * 2.2 + ph) * 0.1;
    } else {
      y += Math.sin(t * 0.8 + ph) * 0.03;
    }

    const fade = d > 140 ? Math.max(0, 1 - (d - 140) / 80) : 1;
    if (c.sp.material) c.sp.material.opacity = fade;
    c.sp.visible = fade > 0.04;
    c._upgradePose = {x, y, z};
    return c._upgradePose;
  }

  return updateCritter;
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {enhanceWildlife});
}
