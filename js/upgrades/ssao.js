// Opt-in SSAO for the ground view. Classic script; loads Three.js r160 addons on demand
// from the same CDN pin as index.html (three@0.160.0). Does not change existing files.
// Outdoor defaults: kernelRadius 12, minDistance / maxDistance tuned for a 1.7 m eye height.

const THREE_R160_ADDONS = 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm';

async function loadSSAOAddons() {
  const [{EffectComposer}, {RenderPass}, {SSAOPass}, {OutputPass}] = await Promise.all([
    import(THREE_R160_ADDONS + '/postprocessing/EffectComposer.js'),
    import(THREE_R160_ADDONS + '/postprocessing/RenderPass.js'),
    import(THREE_R160_ADDONS + '/postprocessing/SSAOPass.js'),
    import(THREE_R160_ADDONS + '/postprocessing/OutputPass.js')
  ]);
  return {EffectComposer, RenderPass, SSAOPass, OutputPass};
}

async function setupSSAO(renderer, scene, camera, opts) {
  opts = opts || {};
  const {EffectComposer, RenderPass, SSAOPass, OutputPass} = await loadSSAOAddons();
  const w = renderer.domElement.clientWidth || renderer.domElement.width || 1;
  const h = renderer.domElement.clientHeight || renderer.domElement.height || 1;
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const ssao = new SSAOPass(scene, camera, w, h, opts.kernelSize || 32);
  ssao.kernelRadius = opts.kernelRadius == null ? 12 : opts.kernelRadius;
  ssao.minDistance = opts.minDistance == null ? 0.0025 : opts.minDistance;
  ssao.maxDistance = opts.maxDistance == null ? 0.12 : opts.maxDistance;
  composer.addPass(ssao);
  composer.addPass(new OutputPass());

  function resize(width, height) {
    const W = width || renderer.domElement.clientWidth;
    const H = height || renderer.domElement.clientHeight;
    composer.setSize(W, H);
    ssao.setSize(W, H);
  }
  function render() { composer.render(); }
  function dispose() { composer.dispose(); ssao.dispose(); }

  return {composer, ssao, resize, render, dispose};
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {setupSSAO});
}
