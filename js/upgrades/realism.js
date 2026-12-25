// Preview toggle for the opt-in realism upgrades. Off unless the Realism button is on, the address has ?realism=1, or it has ?upgrades=1.
// ?upgrades=1 also turns on mobile/tablet quality guarding. Without that flag the existing Realism preview path is unchanged.
// Applies only inside the drawn Stand here ground view. Easy to remove: delete this file, its script tag, the button, and the three Realism calls in js/ground.js.

const Realism = {
  on: false,
  session: null,

  enabled() { return !!this.on; },

  readFlag() {
    try {
      const p = new URLSearchParams(location.search);
      return p.get('realism') === '1' || p.get('upgrades') === '1';
    } catch (e) { return false; }
  },

  upgradesFlag() {
    try { return new URLSearchParams(location.search).get('upgrades') === '1'; } catch (e) { return false; }
  },

  writeFlag(on) {
    try {
      const u = new URL(location.href);
      if (on) u.searchParams.set('realism', '1');
      else u.searchParams.delete('realism');
      history.replaceState(null, '', u.pathname + u.search + u.hash);
    } catch (e) {}
  },

  syncButton() {
    const b = document.getElementById('b-realism');
    if (!b) return;
    b.setAttribute('aria-pressed', this.on ? 'true' : 'false');
    b.textContent = this.on ? 'Realism on' : 'Realism';
  },

  set(on, restartGround) {
    this.on = !!on;
    this.writeFlag(this.on);
    this.syncButton();
    if (restartGround && typeof G !== 'undefined' && G.run && G.lat != null) {
      const lat = G.lat, lng = G.lng;
      if (typeof exitGround === 'function') exitGround();
      if (typeof enterGround === 'function') enterGround(lat, lng);
    }
  },

  attach(ctx) {
    this.dispose();
    if (!this.on || !ctx || !window.LivingUpgrades) return;
    const U = window.LivingUpgrades, T = ctx.T || window.THREE;
    const session = {ctx, windMats: [], ao: null, lod: null, updateCritter: null, lighting: null, atmosphere: null, terrainMesh: null, quality: null, fps: null, upgrades: this.upgradesFlag()};
    this.session = session;

    const guard = session.upgrades;
    let config = null;
    if (guard && typeof U.detectQualityTier === 'function') {
      try {
        const flags = typeof U.upgradeFlags === 'function' ? U.upgradeFlags() : {};
        session.quality = U.detectQualityTier(flags.quality ? {tier: flags.quality} : {});
        config = session.quality.config;
        session.aoRequest = flags.ao || 'gtao';
        session.lodWanted = flags.lod !== false;
      } catch (e) {
        console.warn('Upgrade quality tier failed; continuing with desktop defaults', e);
        config = null;
      }
    }

    const step = (name, fn) => {
      try { return fn(); } catch (e) { console.warn('Realism upgrade skipped: ' + name, e); return null; }
    };

    session.lighting = step('lighting', () => U.setupCinematicLighting(T, ctx.scene, ctx.ren));
    if (guard && config && typeof U.applyQualityToRenderer === 'function') step('renderer quality', () => U.applyQualityToRenderer(ctx.ren, config));
    if (guard && config && session.lighting && typeof U.applyQualityToSun === 'function') {
      step('sun quality', () => U.applyQualityToSun(session.lighting.sun, config));
    }
    session.atmosphere = step('atmosphere', () => U.setupRicherAtmosphere(T, ctx.scene, ctx.ren));
    if (session.atmosphere && ctx.dome) ctx.dome.visible = false;
    step('terrain blending', () => U.setupAdvancedTerrainMaterial(ctx.gmat, {}));

    const terrainMesh = ctx.scene.children.find(o => o.isMesh && o.material === ctx.gmat);
    session.terrainMesh = terrainMesh || null;

    const plants = [];
    ctx.scene.traverse(o => { if (o.isInstancedMesh) plants.push(o); });
    step('wind', () => {
      for (const mesh of plants) {
        if (mesh.material) {
          const leaf = !!(mesh.material.alphaTest || (mesh.material.side === T.DoubleSide));
          U.addWind(mesh.material, leaf ? 0.9 : 0.18, leaf);
          session.windMats.push(mesh.material);
        }
        U.attachWindPhase(mesh, mesh.count);
      }
    });
    step('shadows', () => U.enableShadows(terrainMesh, plants));
    step('vegetation materials', () => U.createVegetationMaterials(T, {barkTex: ctx.btex, leafTex: ctx.ltex}));

    if (ctx.water) {
      step('water', () => {
        const next = U.createAdvancedWater(T, ctx.wgeo, ctx.water.material && ctx.water.material.alphaMap, ctx.panorama);
        if (next) {
          session.waterPrev = ctx.water.material;
          ctx.water.material = next;
        }
      });
    }

    session.updateCritter = step('wildlife', () => U.enhanceWildlife(T, ctx.critters || [], ctx.scene));

    if (!guard || session.lodWanted !== false) {
      step('terrain lod', () => {
        session.lod = new U.TerrainLODStreamer({
          THREE: T, scene: ctx.scene, material: ctx.gmat, hAt: ctx.hAt, lat: ctx.lat, lng: ctx.lng,
          loadSatellite: async () => ctx.stex
        });
        session.lod.viewRadius = 1;
        if (guard && config && typeof U.applyQualityToLOD === 'function') U.applyQualityToLOD(session.lod, config);
        session.lodBusy = true;
        session.lod.update(ctx.cam.position).then(() => {
          session.lodBusy = false;
          if (this.session !== session) return;
          if (terrainMesh && session.lod.chunks.size) terrainMesh.visible = false;
        }).catch(() => {
          session.lodBusy = false;
          if (terrainMesh) terrainMesh.visible = true;
        });
      });
    }

    const startAO = (kind) => {
      if (kind === 'none' || !kind) return;
      const setup = kind === 'ssao' ? U.setupSSAO : U.setupGTAO;
      if (typeof setup !== 'function') return;
      Promise.resolve().then(() => setup(ctx.ren, ctx.scene, ctx.cam)).then(ao => {
        if (this.session !== session) { try { ao.dispose(); } catch (e) {} return; }
        session.ao = ao;
        try { ao.resize(); } catch (e) {}
      }).catch(err => {
        console.warn('Ambient occlusion unavailable; drawing without it', err);
        session.ao = null;
      });
    };

    if (guard) {
      let kind = session.aoRequest || 'gtao';
      if (typeof U.resolveAO === 'function') kind = U.resolveAO(kind, config || {ao: 'gtao'});
      startAO(kind);
      if (typeof U.createAdaptiveFPSMonitor === 'function' && session.quality) {
        session.fps = U.createAdaptiveFPSMonitor(session.quality, {
          onChange(tier, next) {
            try { if (typeof U.applyQualityToRenderer === 'function') U.applyQualityToRenderer(ctx.ren, next); } catch (e) {}
            try { if (session.lighting && typeof U.applyQualityToSun === 'function') U.applyQualityToSun(session.lighting.sun, next); } catch (e) {}
            try { if (session.lod && typeof U.applyQualityToLOD === 'function') U.applyQualityToLOD(session.lod, next); } catch (e) {}
            if (next && next.ao === 'none' && session.ao) {
              try { session.ao.dispose(); } catch (e) {}
              session.ao = null;
            }
          }
        });
      }
    } else {
      startAO('gtao');
    }
  },

  frame(t, dt, cam, hull) {
    const s = this.session;
    if (!this.on || !s) return false;
    const ctx = s.ctx;
    try {
      if (s.fps) s.fps.sample(dt);
      if (s.lighting) s.lighting.update(t, cam.position);
      if (s.atmosphere) {
        s.atmosphere.update(t, s.lighting ? s.lighting.sun.position : cam.position);
        if (s.atmosphere.dome) s.atmosphere.dome.position.copy(cam.position);
      }
      if (s.windMats.length) window.LivingUpgrades.updateWindUniforms(s.windMats, t);
      if (ctx.water) window.LivingUpgrades.updateAdvancedWater(ctx.water.material, t, hull);
      window.LivingUpgrades.updateAdvancedTerrain(ctx.gmat, t);

      const plants = [];
      ctx.scene.traverse(o => { if (o.isInstancedMesh) plants.push(o); });
      window.LivingUpgrades.updateVegetationLOD(plants, cam.position);

      if (ctx.critters) {
        for (const c of ctx.critters) {
          if (!c._realismReady) {
            window.LivingUpgrades.enhanceWildlife(ctx.T, [c], ctx.scene);
            c._realismReady = true;
          }
          if (s.updateCritter) {
            const pose = s.updateCritter(c, t, dt, cam.position);
            if (pose) c.sp.position.set(pose.x, ctx.hAt(pose.x, pose.z) + pose.y + (c.sz || 1) * .1, pose.z);
          }
        }
      }
      if (s.lod && !s.lodBusy) {
        s.lodBusy = true;
        s.lod.update(cam.position).then(() => { s.lodBusy = false; }).catch(() => { s.lodBusy = false; });
      }
      if (s.ao) { s.ao.render(); return true; }
    } catch (e) {}
    return false;
  },

  resize() {
    if (this.session && this.session.ao) this.session.ao.resize();
  },

  dispose() {
    const s = this.session;
    this.session = null;
    if (!s) return;
    try { s.ao && s.ao.dispose(); } catch (e) {}
    try { s.lod && s.lod.dispose(); } catch (e) {}
    if (s.ctx && s.ctx.dome) s.ctx.dome.visible = true;
    if (s.terrainMesh) s.terrainMesh.visible = true;
    if (s.waterPrev && s.ctx && s.ctx.water) s.ctx.water.material = s.waterPrev;
  }
};

(function mountRealismToggle() {
  Realism.on = Realism.readFlag();
  const stand = document.getElementById('b-stand');
  const row = stand && stand.parentNode;
  let b = document.getElementById('b-realism');
  if (!b && row) {
    b = document.createElement('button');
    b.className = 'pill';
    b.id = 'b-realism';
    b.type = 'button';
    b.title = 'Preview the drawn Stand here realism upgrades';
    row.append(b);
  }
  if (b) b.onclick = () => Realism.set(!Realism.on, true);
  Realism.syncButton();
  window.Realism = Realism;
})();
