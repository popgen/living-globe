// Master integration notes for the opt-in realism upgrades.
// None of these files are loaded by index.html. Existing files stay untouched.
// The live page uses classic scripts and global THREE from three@0.160.0 (see index.html).
// Add script tags AFTER js/ground.js only when you choose to wire a module in.
//
// Real hooks from the current ground view (js/ground.js):
//   enterGround(lat, lng) builds the scene.
//   Locals inside enterGround: T/THREE, ren, scene, cam, sun, dome, panorama,
//     gmat, stex, geo, water, wnm, hull, hAt, wet, cover, start, size, P, critters, crowns.
//   Frame loop: frame(now) with t = now/1000, dt, cam.position from P and hAt, ren.render(scene, cam).
//   Water mask canvas mc -> alphaMap; sky photo panorama; hull.set(boat.ship.position.x, boat.ship.rotation.y, boat.ship.position.z).
//   Vegetation InstancedMesh: trunk, core, cards, grass. Textures: btex bark, ltex leaves, grassTexture().
//   Wildlife sprites: critters[{sp, it, mode, hx, hz, lift, ph, r, sz}], modes fly|buzz|roam|swim|still.
//   Terrarium decode: hd[p*4]*256 + hd[p*4+1] + hd[p*4+2]/256 - 32768.
//   js/vegetation.js helpers: barkTexture, leafTexture, grassTexture, waterNormals, skyDome, treeForms.
//   js/sailing.js: sailing(...) returns {frame, ship, aboard}.
//   js/shorelife.js: shoreLife(scene, P, hAt, wet, token, crowns).
//   js/immersive.js is the Street View walk, not this 3D ground view.
//
// Suggested script order if wiring later (do not add these tags until review):
//   js/upgrades/wind.js
//   js/upgrades/advanced-water.js
//   js/upgrades/advanced-terrain-blending.js
//   js/upgrades/lighting.js
//   js/upgrades/atmosphere.js
//   js/upgrades/vegetation-materials.js
//   js/upgrades/wildlife.js
//   js/upgrades/terrain-lod-streaming.js
//   js/upgrades/ssao.js
//   js/upgrades/gtao.js
//
// Exact call order inside enterGround, after the renderer/scene/camera exist and before the frame loop:
//
//   const lighting = setupCinematicLighting(T, scene, ren);
//   const atmosphere = setupRicherAtmosphere(T, scene, ren);
//   setupAdvancedTerrainMaterial(gmat, {});
//   enableShadows(terrainMesh, crowns.concat(grass ? [grass] : []));
//   const veg = createVegetationMaterials(T, {barkTex: btex, leafTex: ltex, grassTex: grassTexture()});
//   // optional: swap veg.* onto the InstancedMesh materials, then attachWindPhase(mesh) for each InstancedMesh
//   water.material = createAdvancedWater(T, wgeo, water.material.alphaMap, panorama);
//   const updateCritter = enhanceWildlife(T, critters, scene);
//   const lod = new TerrainLODStreamer({THREE: T, scene, material: gmat, hAt, lat, lng,
//     loadSatellite: async (cx, cz, size) => stex});
//   // Pick ONE of SSAO or GTAO, not both:
//   const ao = await setupGTAO(ren, scene, cam); // or await setupSSAO(ren, scene, cam)
//   addEventListener('resize', () => ao.resize());
//
// Frame-loop updates, next to the existing water/critter/boat updates:
//
//   lighting.update(t, cam.position);
//   atmosphere.update(t, lighting.sun.position);
//   atmosphere.dome.position.copy(cam.position);
//   updateWindUniforms([veg.trunkMat, veg.crownMat, veg.cardMat, veg.grassMat], t);
//   updateAdvancedWater(water.material, t, hull);
//   updateAdvancedTerrain(gmat, t);
//   updateVegetationLOD(crowns, cam.position);
//   for (const c of critters) {
//     const pose = updateCritter(c, t, dt, cam.position);
//     if (pose) c.sp.position.set(pose.x, hAt(pose.x, pose.z) + pose.y + c.sz * .1, pose.z);
//   }
//   lod.update(cam.position);
//   ao.render(); // instead of ren.render(scene, cam)
//
// Independent testing: load one upgrade script in the console after Stand here, call its setup
// against G.dbg / the live scene if you expose locals, and leave the other modules unloaded.
// Slope placement helper: slopeRejectPlacement(x, z, hAt, wet) before pushing a plant.
//
// This file is documentation only.
void 0;
