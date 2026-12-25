// Opt-in mobile / tablet performance tiers for the ground view.
// Classic script, Three.js r160 global THREE (index.html loads three@0.160.0 as a classic script).
// Nothing here runs unless a caller invokes it, and callers should only do that when
// isUpgradesEnabled() (js/upgrades/integration-guide.js) sees ?upgrades=1.
//
// Detects phones, tablets, touch devices and low-power hardware, then returns an adaptive
// quality config: DPR cap, shadow map size, LOD ring scaling, SSAO/GTAO allowed or not,
// vegetation and wildlife budgets. createAdaptiveFPSMonitor() lowers or raises the tier
// at runtime from measured frame times.

const MOBILE_TIERS = {
  low: {
    name: 'low',
    dprCap: 1,
    shadowMapSize: 512,
    shadows: false,
    lodRingScale: 0.5,        // multiply LOD ring distances; fewer high-detail chunks
    lodSegments: [48, 24, 8], // suggested replacement for LOD_RINGS [96, 48, 16]
    ao: 'none',               // no SSAO / GTAO
    vegetationBudget: 0.35,   // fraction of desktop instance counts
    grassBudget: 0.25,
    wildlifeBudget: 0.5,
    anisotropy: 2,
    antialias: false
  },
  medium: {
    name: 'medium',
    dprCap: 1.5,
    shadowMapSize: 1024,
    shadows: true,
    lodRingScale: 0.75,
    lodSegments: [64, 32, 12],
    ao: 'none',
    vegetationBudget: 0.65,
    grassBudget: 0.5,
    wildlifeBudget: 0.75,
    anisotropy: 4,
    antialias: true
  },
  high: {
    name: 'high',
    dprCap: 2,
    shadowMapSize: 2048,
    shadows: true,
    lodRingScale: 1,
    lodSegments: [96, 48, 16],
    ao: 'gtao',
    vegetationBudget: 1,
    grassBudget: 1,
    wildlifeBudget: 1,
    anisotropy: 8,
    antialias: true
  }
};

function detectDeviceProfile(nav) {
  nav = nav || (typeof navigator !== 'undefined' ? navigator : {});
  const ua = String(nav.userAgent || '');
  const touchPoints = nav.maxTouchPoints || 0;
  const coarse = typeof matchMedia === 'function' ? matchMedia('(pointer: coarse)').matches : false;
  const iPadOS = /Macintosh/.test(ua) && touchPoints > 1; // iPadOS reports a desktop UA
  const phone = /Android.*Mobile|iPhone|iPod|Windows Phone|Mobile/i.test(ua);
  const tablet = iPadOS || /iPad|Android(?!.*Mobile)|Tablet|Silk/i.test(ua);
  const touch = touchPoints > 0 || coarse;
  const cores = nav.hardwareConcurrency || 4;
  const memoryGB = nav.deviceMemory || null; // Chromium only
  const shortSide = typeof screen !== 'undefined' ? Math.min(screen.width || 0, screen.height || 0) : 0;
  const dpr = typeof devicePixelRatio === 'number' ? devicePixelRatio : 1;
  let gpu = '';
  try {
    const c = document.createElement('canvas');
    const gl = c.getContext('webgl') || c.getContext('experimental-webgl');
    const ext = gl && gl.getExtension('WEBGL_debug_renderer_info');
    if (gl && ext) gpu = String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) || '');
  } catch (e) {}
  const weakGPU = /Mali-4|Mali-T|Adreno \(TM\) [1-4]\d\d|PowerVR SGX|Intel.*HD Graphics [2-4]\d\d\b/i.test(gpu);
  const lowPower = cores <= 4 || (memoryGB != null && memoryGB <= 4) || weakGPU;
  return {phone, tablet, touch, cores, memoryGB, shortSide, dpr, gpu, lowPower,
    mobile: phone || tablet || (touch && shortSide > 0 && shortSide <= 1024)};
}

// Returns {tier, profile, config}. opts.tier forces 'low' | 'medium' | 'high'.
// URL override for testing: ?upgrades=1&quality=low|medium|high
function detectQualityTier(opts) {
  opts = opts || {};
  const profile = detectDeviceProfile();
  let tier = opts.tier || null;
  if (!tier) {
    try {
      const q = new URLSearchParams(location.search).get('quality');
      if (q && MOBILE_TIERS[q]) tier = q;
    } catch (e) {}
  }
  if (!tier) {
    if (profile.phone || (profile.mobile && profile.lowPower)) tier = 'low';
    else if (profile.mobile || profile.lowPower) tier = 'medium';
    else tier = 'high';
  }
  const config = Object.assign({}, MOBILE_TIERS[tier]);
  // Ambient occlusion is never enabled on phones, tablets or touch devices.
  if (profile.mobile) config.ao = 'none';
  return {tier, profile, config};
}

// Apply renderer-side settings. Safe to call with the enterGround renderer (ren).
function applyQualityToRenderer(renderer, config) {
  if (!renderer || !config) return;
  const dpr = typeof devicePixelRatio === 'number' ? devicePixelRatio : 1;
  renderer.setPixelRatio(Math.min(config.dprCap, dpr));
  if (renderer.shadowMap) {
    renderer.shadowMap.enabled = !!config.shadows && renderer.shadowMap.enabled;
  }
}

// Apply to the sun returned by setupCinematicLighting (lighting.sun).
function applyQualityToSun(sun, config) {
  if (!sun || !sun.shadow || !config) return;
  sun.castShadow = !!config.shadows;
  sun.shadow.mapSize.set(config.shadowMapSize, config.shadowMapSize);
  if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; }
}

// Scale a TerrainLODStreamer: smaller view radius and ring distances on weaker devices.
function applyQualityToLOD(streamer, config) {
  if (!streamer || !config) return;
  streamer.lodRingScale = config.lodRingScale;
  if (config.name === 'low') streamer.viewRadius = Math.min(streamer.viewRadius || 3, 2);
  else if (config.name === 'medium') streamer.viewRadius = Math.min(streamer.viewRadius || 3, 3);
}

// Which AO pass is allowed: requested is 'ssao' | 'gtao' | 'none'.
function resolveAO(requested, config) {
  if (!config || config.ao === 'none') return 'none';
  return requested === 'ssao' || requested === 'gtao' ? requested : config.ao;
}

// Budget helpers: trim instance counts / critter lists without touching source arrays.
function budgetCount(total, fraction) {
  return Math.max(0, Math.floor(total * (fraction == null ? 1 : fraction)));
}

// Measures frame time and steps the tier down when FPS stays low, up when it stays high.
//   const fps = createAdaptiveFPSMonitor(tierResult, {onChange(next) {...}});
//   fps.sample(dt) in the frame loop.
function createAdaptiveFPSMonitor(tierResult, opts) {
  opts = opts || {};
  const order = ['low', 'medium', 'high'];
  const windowSec = opts.windowSec || 3;
  const downFPS = opts.downFPS || 28;
  const upFPS = opts.upFPS || 55;
  const floor = opts.minTier || 'low';
  const ceiling = tierResult && tierResult.tier ? tierResult.tier : 'high';
  let current = ceiling, acc = 0, frames = 0, cooldown = 0;
  return {
    get tier() { return current; },
    sample(dt) {
      if (!(dt > 0)) return null;
      acc += dt; frames++;
      if (cooldown > 0) cooldown -= dt;
      if (acc < windowSec) return null;
      const fps = frames / acc;
      acc = 0; frames = 0;
      if (cooldown > 0) return null;
      const i = order.indexOf(current);
      let next = current;
      if (fps < downFPS && i > order.indexOf(floor)) next = order[i - 1];
      else if (fps > upFPS && i < order.indexOf(ceiling)) next = order[i + 1];
      if (next === current) return null;
      current = next;
      cooldown = windowSec * 2;
      const config = Object.assign({}, MOBILE_TIERS[current]);
      if (tierResult && tierResult.profile && tierResult.profile.mobile) config.ao = 'none';
      if (typeof opts.onChange === 'function') opts.onChange(current, config, fps);
      return {tier: current, config, fps};
    }
  };
}

if (typeof window !== 'undefined') {
  window.LivingUpgrades = window.LivingUpgrades || {};
  Object.assign(window.LivingUpgrades, {
    MOBILE_TIERS, detectDeviceProfile, detectQualityTier, applyQualityToRenderer,
    applyQualityToSun, applyQualityToLOD, resolveAO, budgetCount, createAdaptiveFPSMonitor
  });
}
