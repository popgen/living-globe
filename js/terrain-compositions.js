// Base-layer ground compositions for Stand here. Classic script.
// compositionAt(lat, lng, local) picks a named region first, then a climate and local-colour fallback.

const TERRAIN_COMPOSITIONS = {
  volcanic: {id:'volcanic', label:'volcanic rock', ground:'rock', vegetation:'none', trees:0, shrubs:0, grass:0, wildlife:false, tint:0x6a6560},
  bare_rock: {id:'bare_rock', label:'bare rock', ground:'rock', vegetation:'none', trees:0, shrubs:0, grass:0, wildlife:false, tint:0x7a756c},
  desert: {id:'desert', label:'desert sand', ground:'sand', vegetation:'sparse', trees:0.04, shrubs:0.25, grass:0, wildlife:true, tint:0xc2a36b},
  ice: {id:'ice', label:'ice', ground:'ice', vegetation:'none', trees:0, shrubs:0, grass:0, wildlife:false, tint:0xe8eef2},
  tundra: {id:'tundra', label:'tundra', ground:'soil', vegetation:'low', trees:0.12, shrubs:0.45, grass:0.35, wildlife:true, tint:0x8d9178},
  boreal: {id:'boreal', label:'boreal forest', ground:'soil', vegetation:'forest', trees:0.85, shrubs:0.35, grass:0.4, wildlife:true, tint:0x6d7d62},
  temperate_forest: {id:'temperate_forest', label:'temperate forest', ground:'soil', vegetation:'forest', trees:0.9, shrubs:0.4, grass:0.7, wildlife:true, tint:0x6f8a55},
  grassland: {id:'grassland', label:'grassland', ground:'soil', vegetation:'grass', trees:0.15, shrubs:0.2, grass:1, wildlife:true, tint:0x8aa15a},
  savanna: {id:'savanna', label:'savanna', ground:'soil', vegetation:'grass', trees:0.28, shrubs:0.25, grass:0.9, wildlife:true, tint:0xa3a15c},
  rainforest: {id:'rainforest', label:'rainforest', ground:'soil', vegetation:'dense', trees:1, shrubs:0.55, grass:0.35, wildlife:true, tint:0x3f6b38},
  mediterranean: {id:'mediterranean', label:'mediterranean scrub', ground:'soil', vegetation:'scrub', trees:0.4, shrubs:0.7, grass:0.45, wildlife:true, tint:0x8d8a55},
  wetland: {id:'wetland', label:'wetland', ground:'soil', vegetation:'wet', trees:0.35, shrubs:0.4, grass:0.8, wildlife:true, tint:0x5f7d52}
};

// lat, lng, radius km. More specific places are listed before broad climate boxes.
const TERRAIN_REGIONS = [
  {name:'Kilauea', composition:'volcanic', lat:19.41, lng:-155.28, r:28},
  {name:'Mauna Loa', composition:'volcanic', lat:19.48, lng:-155.61, r:32},
  {name:'Mauna Kea summit', composition:'volcanic', lat:19.82, lng:-155.47, r:14},
  {name:'Haleakala', composition:'volcanic', lat:20.71, lng:-156.25, r:16},
  {name:'Etna', composition:'volcanic', lat:37.75, lng:14.99, r:18},
  {name:'Vesuvius', composition:'volcanic', lat:40.82, lng:14.43, r:8},
  {name:'Stromboli', composition:'volcanic', lat:38.79, lng:15.21, r:5},
  {name:'Fuji', composition:'volcanic', lat:35.36, lng:138.73, r:16},
  {name:'Aso', composition:'volcanic', lat:32.88, lng:131.10, r:14},
  {name:'Kilimanjaro', composition:'volcanic', lat:-3.07, lng:37.35, r:22},
  {name:'Nyiragongo', composition:'volcanic', lat:-1.52, lng:29.25, r:12},
  {name:'Erta Ale', composition:'volcanic', lat:13.60, lng:40.67, r:14},
  {name:'Teide', composition:'volcanic', lat:28.27, lng:-16.64, r:12},
  {name:'Eyjafjallajokull', composition:'volcanic', lat:63.63, lng:-19.62, r:16},
  {name:'Katla', composition:'volcanic', lat:63.63, lng:-19.05, r:18},
  {name:'Askja', composition:'volcanic', lat:65.03, lng:-16.75, r:16},
  {name:'Vatnajokull volcanic', composition:'volcanic', lat:64.42, lng:-17.33, r:40},
  {name:'St Helens', composition:'volcanic', lat:46.20, lng:-122.18, r:12},
  {name:'Rainier summit', composition:'bare_rock', lat:46.85, lng:-121.76, r:8},
  {name:'Popocatepetl', composition:'volcanic', lat:19.02, lng:-98.62, r:12},
  {name:'Colima', composition:'volcanic', lat:19.51, lng:-103.62, r:10},
  {name:'Cotopaxi', composition:'volcanic', lat:-0.68, lng:-78.44, r:12},
  {name:'Villarrica', composition:'volcanic', lat:-39.42, lng:-71.93, r:10},
  {name:'Bromo', composition:'volcanic', lat:-7.94, lng:112.95, r:10},
  {name:'Merapi', composition:'volcanic', lat:-7.54, lng:110.45, r:10},
  {name:'Krakatoa', composition:'volcanic', lat:-6.10, lng:105.42, r:8},
  {name:'Taal', composition:'volcanic', lat:14.00, lng:120.99, r:8},
  {name:'Mayon', composition:'volcanic', lat:13.26, lng:123.69, r:10},
  {name:'White Island', composition:'volcanic', lat:-37.52, lng:177.18, r:6},
  {name:'Ruapehu', composition:'volcanic', lat:-39.28, lng:175.57, r:12},
  {name:'Erebus', composition:'volcanic', lat:-77.53, lng:167.17, r:16},
  {name:'Sahara', composition:'desert', south:16, north:32, west:-16, east:34},
  {name:'Arabian Desert', composition:'desert', south:16, north:32, west:36, east:59},
  {name:'Kalahari', composition:'desert', south:-28, north:-20, west:19, east:26},
  {name:'Namib', composition:'desert', south:-28, north:-17, west:12, east:16},
  {name:'Atacama', composition:'desert', south:-27, north:-18, west:-71, east:-68},
  {name:'Australian deserts', composition:'desert', south:-30, north:-20, west:120, east:140},
  {name:'Sonoran', composition:'desert', south:28, north:35, west:-116, east:-109},
  {name:'Gobi', composition:'desert', south:40, north:46, west:96, east:112},
  {name:'Antarctic ice', composition:'ice', south:-90, north:-67, west:-180, east:180},
  {name:'Greenland ice', composition:'ice', south:68, north:84, west:-55, east:-30},
  {name:'Amazon', composition:'rainforest', south:-12, north:4, west:-74, east:-50},
  {name:'Congo rainforest', composition:'rainforest', south:-4, north:4, west:12, east:30},
  {name:'Southeast Asia rainforest', composition:'rainforest', south:-8, north:8, west:95, east:141},
  {name:'Siberian tundra', composition:'tundra', south:66, north:76, west:50, east:180},
  {name:'Canadian tundra', composition:'tundra', south:64, north:74, west:-120, east:-70},
  {name:'Boreal Canada', composition:'boreal', south:52, north:64, west:-130, east:-60},
  {name:'Boreal Eurasia', composition:'boreal', south:55, north:66, west:20, east:140},
  {name:'Serengeti', composition:'savanna', south:-4, north:-1, west:33, east:36},
  {name:'Sahel', composition:'savanna', south:10, north:16, west:-16, east:35},
  {name:'US Great Plains', composition:'grassland', south:32, north:49, west:-104, east:-96},
  {name:'Pampas', composition:'grassland', south:-39, north:-30, west:-64, east:-57},
  {name:'Mediterranean basin', composition:'mediterranean', south:31, north:44, west:-6, east:36}
];

function terrainKm(lat1, lng1, lat2, lng2) {
  const dy = (lat1 - lat2) * 111.32;
  const dx = (lng1 - lng2) * 111.32 * Math.cos(lat1 * Math.PI / 180);
  return Math.hypot(dx, dy);
}

function inBox(lat, lng, box) {
  return lat >= box.south && lat <= box.north && lng >= box.west && lng <= box.east;
}

function localLooksIce(local) {
  if (!local || !local.rgb) return false;
  const [r, g, b] = local.rgb, avg = (r + g + b) / 3;
  return avg > 200 && Math.max(r, g, b) - Math.min(r, g, b) < 28;
}

function localLooksSand(local) {
  if (!local || !local.rgb) return false;
  const [r, g, b] = local.rgb;
  return r > 140 && g > 110 && r > b * 1.15 && g > b && g < r * 1.05;
}

function localLooksBare(local) {
  if (!local || !local.rgb) return false;
  const [r, g, b] = local.rgb, avg = (r + g + b) / 3;
  const greenish = g > r * 1.05 && g > b * 1.05;
  return !greenish && avg < 150;
}

function climateFallback(lat, lng, local) {
  const a = Math.abs(lat), elev = local && local.elev || 0;
  if (a >= 72 || (localLooksIce(local) && (a > 60 || elev > 3500))) return TERRAIN_COMPOSITIONS.ice;
  if (elev > 4200 && localLooksBare(local)) return TERRAIN_COMPOSITIONS.bare_rock;
  if (a >= 66) return TERRAIN_COMPOSITIONS.tundra;
  if (a >= 55) return TERRAIN_COMPOSITIONS.boreal;
  if (localLooksSand(local) && a < 40) return TERRAIN_COMPOSITIONS.desert;
  if (localLooksBare(local) && (elev > 1800 || (local && local.slope > 0.35))) return TERRAIN_COMPOSITIONS.volcanic;
  if (localLooksBare(local)) return TERRAIN_COMPOSITIONS.bare_rock;
  if (a < 12 && local && local.rgb && local.rgb[1] > local.rgb[0]) return TERRAIN_COMPOSITIONS.rainforest;
  if (a < 23 && local && local.rgb && local.rgb[1] > local.rgb[0] * 1.02) return TERRAIN_COMPOSITIONS.savanna;
  if (local && local.rgb && local.rgb[1] > local.rgb[0] * 1.04) return a > 40 ? TERRAIN_COMPOSITIONS.temperate_forest : TERRAIN_COMPOSITIONS.grassland;
  if (a < 35) return TERRAIN_COMPOSITIONS.mediterranean;
  return TERRAIN_COMPOSITIONS.temperate_forest;
}

function compositionAt(lat, lng, local) {
  let best = null, bestKm = 1e9;
  for (const region of TERRAIN_REGIONS) {
    if (region.r != null) {
      const d = terrainKm(lat, lng, region.lat, region.lng);
      if (d <= region.r && d < bestKm) { best = region; bestKm = d; }
    }
  }
  if (!best) {
    for (const region of TERRAIN_REGIONS) {
      if (region.r == null && inBox(lat, lng, region)) { best = region; break; }
    }
  }
  const base = best ? TERRAIN_COMPOSITIONS[best.composition] : climateFallback(lat, lng, local);
  const out = Object.assign({region: best ? best.name : 'local climate'}, base);
  // A named vegetated region can still be bare on the exact pixel under the zoom point.
  if (out.vegetation !== 'none' && localLooksBare(local) && local && local.slope > 0.28) {
    return Object.assign({region: out.region + ' / bare slope'}, TERRAIN_COMPOSITIONS.bare_rock);
  }
  if (out.vegetation !== 'none' && localLooksIce(local) && (Math.abs(lat) > 60 || (local && local.elev > 3000))) {
    return Object.assign({region: out.region + ' / ice'}, TERRAIN_COMPOSITIONS.ice);
  }
  return out;
}

if (typeof window !== 'undefined') {
  window.TERRAIN_COMPOSITIONS = TERRAIN_COMPOSITIONS;
  window.TERRAIN_REGIONS = TERRAIN_REGIONS;
  window.compositionAt = compositionAt;
}
