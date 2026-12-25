// Master integration guide for the opt-in realism upgrades, gated behind ?upgrades=1.
//
// This folder is additive: no existing file (index.html, js/ground.js, js/vegetation.js,
// js/immersive.js, js/shorelife.js, js/sailing.js, js/globe.js) is changed by these modules.
// On feature/realism-upgrades the upgrade scripts are loaded by index.html, but they only run when
// js/upgrades/realism.js sees the Realism button, ?realism=1, or ?upgrades=1.
// ?upgrades=1 additionally applies the mobile/tablet quality tier from mobile-optimization.js.
//
// The live page uses classic scripts and the global THREE from
//   <script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
// so these files are classic scripts too (no import/export). They publish their functions on
// window.LivingUpgrades. The post-processing helpers dynamically import the matching
// three@0.160.0 examples/jsm addons (EffectComposer, SSAOPass, GTAOPass, OutputPass) from jsDelivr.
//
// Feature flag:
//   ?upgrades=1                 enable all upgrades
//   ?upgrades=1&ao=gtao         ambient occlusion: gtao (default on desktop), ssao, or none
//   ?upgrades=1&lod=0           skip terrain LOD streaming
//   ?upgrades=1&quality=low     force a mobile quality tier (low | medium | high)
//   without ?upgrades=1         nothing changes; the ground view behaves exactly as on main
//
// Optional script tags, added AFTER js/ground.js only when wiring is approved
// (loading them alone changes nothing, because no existing code calls them):
//   <script src="js/upgrades/wind.js"></script>
//   <script src="js/upgrades/advanced-water.js"></script>
//   <script src="js/upgrades/advanced-terrain-blending.js"></script>
//   <script src="js/upgrades/lighting.js"></script>
//   <script src="js/upgrades/atmosphere.js"></script>
//   <script src="js/upgrades/vegetation-materials.js"></script>
//   <script src="js/upgrades/wildlife.js"></script>
//   <script src="js/upgrades/terrain-lod-streaming.js"></script>
//   <script src="js/upgrades/ssao.js"></script>
//   <script src="js/upgrades/gtao.js"></script>
//   <script src="js/upgrades/mobile-optimization.js"></script>
//   <script src="js/upgrades/integration-guide.js"></script>
//
// Real symbols from the current ground view (js/ground.js on main):
//   enterGround(lat, lng) builds the scene; exitGround() tears it down through G.stop.
//   Locals inside enterGround: T (THREE), ren, scene, cam, sun, dome, panorama,
//     gmat, stex, geo, water, wgeo, wnm, hull, hAt, wet, cover, start, size, P, critters, crowns.
//   Frame loop: frame(now), t = now / 1000, dt, cam.position from P and hAt, ren.render(scene, cam).
//   Water: alphaMap from mask canvas mc; sky photo panorama; hull is a Vector3
//     (boat.ship.position.x, boat.ship.rotation.y, boat.ship.position.z).
//   Vegetation InstancedMesh objects: trunk, core, cards, grass (grass is local to its block).
//     Textures: btex bark, ltex leaves, grassTexture().
//   Wildlife sprites: critters[{sp, it, mode, hx, hz, lift, ph, r, sz}], modes fly|buzz|roam|swim|still.
//   Terrarium decode: hd[p*4]*256 + hd[p*4+1] + hd[p*4+2]/256 - 32768.
//   js/vegetation.js helpers: barkTexture, leafTexture, grassTexture, treeForms; waterNormals and skyDome live in js/ground.js.
//   js/sailing.js: sailing(...) returns {frame, ship, aboard, dispose}.
//   js/shorelife.js: shoreLife(scene, P, hAt, wet, token, crowns).
//
// ---------------------------------------------------------------------------
// Master integration (commented; exact opt-in call order)
// ---------------------------------------------------------------------------
//
// 1) Inside enterGround, after the renderer, scene, camera, terrain mesh, water and
//    vegetation exist, and BEFORE the frame loop starts:
//
//   const U = window.LivingUpgrades || {};
//   let up = null;
//   if (isUpgradesEnabled() && window.LivingUpgrades) {
//     const flags = upgradeFlags();
//     const q = U.detectQualityTier();                 // {tier, profile, config}
//     U.applyQualityToRenderer(ren, q.config);
//
//     const lighting = U.setupCinematicLighting(T, scene, ren);
//     U.applyQualityToSun(lighting.sun, q.config);
//     const atmosphere = U.setupRicherAtmosphere(T, scene, ren);
//     dome.visible = false;                            // replaced by the procedural sky dome
//
//     U.setupAdvancedTerrainMaterial(gmat, {});        // chains enterGround's own onBeforeCompile
//     const terrainMesh = scene.children.find(o => o.isMesh && o.material === gmat);
//
//     const veg = U.createVegetationMaterials(T, {barkTex: btex, leafTex: ltex, grassTex: grassTexture()});
//     // Optional swap onto the InstancedMesh materials:
//     //   trunk.material = veg.trunkMat; core.material = veg.crownMat;
//     //   cards.material = veg.cardMat; grass.material = veg.grassMat;
//     // Or add wind to the existing materials:
//     const windMats = [];
//     for (const mesh of crowns) {
//       const leaf = !!(mesh.material.alphaTest || mesh.material.side === T.DoubleSide);
//       U.addWind(mesh.material, leaf ? 0.9 : 0.18, leaf);
//       U.attachWindPhase(mesh, mesh.count);            // per-instance phase
//       windMats.push(mesh.material);
//     }
//     U.enableShadows(terrainMesh, crowns);
//
//     water.material = U.createAdvancedWater(T, wgeo, water.material.alphaMap, panorama);
//     const updateCritter = U.enhanceWildlife(T, critters, scene);
//
//     let lod = null;
//     if (flags.lod) {
//       lod = new U.TerrainLODStreamer({THREE: T, scene, material: gmat, hAt, lat, lng,
//         loadSatellite: async (cx, cz, size) => stex});
//       U.applyQualityToLOD(lod, q.config);
//     }
//
//     let ao = null;
//     const aoKind = U.resolveAO(flags.ao, q.config);  // 'none' on phones/tablets/touch
//     if (aoKind === 'gtao') ao = await U.setupGTAO(ren, scene, cam);
//     else if (aoKind === 'ssao') ao = await U.setupSSAO(ren, scene, cam);
//     if (ao) ao.resize();
//
//     const fps = U.createAdaptiveFPSMonitor(q, {onChange(tier, config) {
//       U.applyQualityToRenderer(ren, config);
//       U.applyQualityToSun(lighting.sun, config);
//       if (lod) U.applyQualityToLOD(lod, config);
//     }});
//
//     up = {lighting, atmosphere, windMats, updateCritter, lod, ao, fps, terrainMesh, veg};
//   }
//
//   // In fit(): if (up && up.ao) up.ao.resize();
//   // In G.stop: dispose up.ao and up.lod, restore dome.visible and terrainMesh.visible.
//
// 2) Frame-loop updates, next to the existing water / critter / boat updates:
//
//   if (up) {
//     up.fps.sample(dt);
//     up.lighting.update(t, cam.position);
//     up.atmosphere.update(t, up.lighting.sun.position);
//     up.atmosphere.dome.position.copy(cam.position);
//     U.updateWindUniforms(up.windMats.concat([up.veg.trunkMat, up.veg.crownMat, up.veg.cardMat, up.veg.grassMat]), t);
//     U.updateAdvancedWater(water.material, t, hull);
//     U.updateAdvancedTerrain(gmat, t);
//     U.updateVegetationLOD(crowns, cam.position);
//     for (const c of critters) {
//       const pose = up.updateCritter(c, t, dt, cam.position);
//       if (pose) c.sp.position.set(pose.x, hAt(pose.x, pose.z) + pose.y + c.sz * .1, pose.z);
//     }
//     if (up.lod) up.lod.update(cam.position);
//   }
//   if (up && up.ao) up.ao.render(); else ren.render(scene, cam);
//
// Slope placement helper, when planting: if (!slopeRejectPlacement(x, z, hAt, wet)) continue;
//
// Independent testing: open the page with ?upgrades=1, load one module script from the console
// after Stand here, and call its setup by hand. Each module only touches the objects passed to it.
// ---------------------------------------------------------------------------

function upgradeSearchParams() {
  try { return new URLSearchParams(location.search); } catch (e) { return new URLSearchParams(''); }
}

// True only when the address contains upgrades=1.
function isUpgradesEnabled() {
  return upgradeSearchParams().get('upgrades') === '1';
}

// Per-module flags. ao: gtao | ssao | none. lod: false only when lod=0.
function upgradeFlags() {
  const p = upgradeSearchParams();
  const ao = (p.get('ao') || 'gtao').toLowerCase();
  return {
    enabled: isUpgradesEnabled(),
    ao: ao === 'ssao' || ao === 'none' ? ao : 'gtao',
    lod: p.get('lod') !== '0',
    quality: p.get('quality') || null
  };
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {isUpgradesEnabled, upgradeFlags});
}
