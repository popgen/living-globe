// Opt-in GTAO for the ground view. Classic script; loads Three.js r160 addons on demand
// from three@0.160.0 examples/jsm. Outdoor defaults: radius 0.45, samples 16, blendIntensity 0.7.

const THREE_R160_GTAO_ADDONS = 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm';

async function loadGTAOAddons() {
  const [{EffectComposer}, {RenderPass}, {GTAOPass}, {OutputPass}] = await Promise.all([
    import(THREE_R160_GTAO_ADDONS + '/postprocessing/EffectComposer.js'),
    import(THREE_R160_GTAO_ADDONS + '/postprocessing/RenderPass.js'),
    import(THREE_R160_GTAO_ADDONS + '/postprocessing/GTAOPass.js'),
    import(THREE_R160_GTAO_ADDONS + '/postprocessing/OutputPass.js')
  ]);
  return {EffectComposer, RenderPass, GTAOPass, OutputPass};
}

async function setupGTAO(renderer, scene, camera, opts) {
  opts = opts || {};
  const {EffectComposer, RenderPass, GTAOPass, OutputPass} = await loadGTAOAddons();
  const w = renderer.domElement.clientWidth || renderer.domElement.width || 1;
  const h = renderer.domElement.clientHeight || renderer.domElement.height || 1;
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const gtao = new GTAOPass(scene, camera, w, h);
  gtao.blendIntensity = opts.blendIntensity == null ? 0.7 : opts.blendIntensity;
  gtao.updateGtaoMaterial({
    radius: opts.radius == null ? 0.45 : opts.radius,
    samples: opts.samples == null ? 16 : opts.samples,
    distanceExponent: opts.distanceExponent == null ? 1 : opts.distanceExponent,
    thickness: opts.thickness == null ? 1 : opts.thickness,
    scale: opts.scale == null ? 1 : opts.scale,
    distanceFallOff: opts.distanceFallOff == null ? 1 : opts.distanceFallOff,
    screenSpaceRadius: false
  });
  gtao.updatePdMaterial({
    lumaPhi: opts.lumaPhi == null ? 10 : opts.lumaPhi,
    depthPhi: opts.depthPhi == null ? 2 : opts.depthPhi,
    normalPhi: opts.normalPhi == null ? 3 : opts.normalPhi,
    radius: opts.denoiseRadius == null ? 8 : opts.denoiseRadius,
    rings: opts.pdRings == null ? 2 : opts.pdRings,
    samples: opts.pdSamples == null ? 16 : opts.pdSamples,
    radiusExponent: opts.pdRadiusExponent == null ? 2 : opts.pdRadiusExponent
  });
  composer.addPass(gtao);
  composer.addPass(new OutputPass());

  function resize(width, height) {
    const W = width || renderer.domElement.clientWidth;
    const H = height || renderer.domElement.clientHeight;
    composer.setSize(W, H);
    gtao.setSize(W, H);
  }
  function render() { composer.render(); }
  function dispose() { composer.dispose(); gtao.dispose(); }

  return {composer, gtao, resize, render, dispose};
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {setupGTAO});
}
