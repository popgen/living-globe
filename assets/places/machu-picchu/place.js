// Machu Picchu citadel, Cusco, Peru. Steep stone terraces at about 2,430 m, walked through Google's linked 360° photos.
// Built from the research and asset pack in assets/machu-picchu/ (see its README, manifest.json and CREDITS.md).
// Who is here: only kinds with accurately located iNaturalist records inside the citadel (within 450 m of the main plaza),
// plus the llamas kept on site. Forest and river species in the pack are left out of this walk on purpose.
LivingPlaces.define('machu-picchu', {
  name: 'Machu Picchu', sub: 'the Inca citadel above the Urubamba, Cusco, Peru', lat: -13.16333, lng: -72.54556,
  terrain: 'steep',         // sighting coordinates cannot say which terrace an animal was on, so ground animals go on the path or at viewpoints
  radiusKm: 0.45, miniZoom: 16.6, miniMaxZoom: 17,   // sharper satellite tiles do not exist here
  pathAt: 'viewpoints',     // stairs and drops are everywhere, so animals stand on the path only at viewpoints marked as level ground
  start: {pano: 'ZJFJVfpqqVgC7yLdCiN32g', lat: -13.163314, lng: -72.545551, heading: 114, pitch: 0},   // on the rocks above the main plaza
  base: 'assets/',
  caption: 'Animals recorded inside the citadel, cut out from real photos. Butterflies and a kestrel pass by anywhere; at the named viewpoints the rest were placed by hand on the walls, rocks and grass. Tap one.',
  // slug: [longest dimension in metres, behaviour, how many, options]
  //   count 0 = only where a viewpoint places it. rate = share of panoramas where it turns up on the path, group = most at once,
  //   move = hops between resting spots (seconds between hops, seconds in the air, metres of reach, metres of lift, peck angle).
  kinds: {
    'mountain-viscacha': [0.36, 'stand', 2, {"rate": 0.22, "group": 2, "move": {"every": 9, "air": 0.45, "reach": 0.5, "lift": 0.14}}],
    'rufous-collared-sparrow': [0.14, 'stand', 3, {"rate": 0.5, "group": 3, "move": {"every": 1.7, "air": 0.28, "reach": 0.4, "lift": 0.05, "peck": 22}}],
    'ochoa-whorltail-iguana': [0.2, 'stand', 1, {"rate": 0.05}],
    'oxyrhopus-erdisii': [0.45, 'stand', 1, {"rate": 0.02, "move": {"glide": 0.5}}],
    'llama': [1.75, 'stand', 0],
    'inca-wren': [0.15, 'stand', 0],
    'blue-and-white-swallow': [0.12, 'stand', 0],
    'white-bellied-hummingbird': [0.1, 'stand', 0],
    'american-kestrel': [0.55, 'fly', 1],
    'andean-condor': [2.9, 'soar', 1, {"far": true, "pitch": 26, "chance": 0.2}],
    'actinote-negra': [0.05, 'flutter', 2],
    'sunburst-satyr': [0.045, 'flutter', 1],
    'madyes-swallowtail': [0.08, 'flutter', 1]
  },
  notes: {
    'mountain-viscacha': "Looks like a rabbit with a long, bushy tail. It spends much of the day sunning and grooming on walls and boulders, and gives a sharp whistle when alarmed. This is the mammal most often recorded in the ruins.",
    'rufous-collared-sparrow': "Grey head striped with black and a rufous collar. It feeds on the ground on seeds and insects and is tame around people. It is the most recorded bird near the citadel.",
    'ochoa-whorltail-iguana': "A small lizard of sunlit steps, rocks and low walls, active through the middle of the day. Males have a lime-green wash along the flanks.",
    'oxyrhopus-erdisii': "Erdis's false coral snake was first described from Machu Picchu and is known only from the Cusco region. Almost nothing has been published about how it lives.",
    'llama': "Llamas here are domestic animals kept on the citadel, not wildlife. They graze the terraces and the plaza lawn in a loose herd.",
    'inca-wren': "The signature bird of the ruins: russet back, white eyebrow and a boldly streaked breast. Pairs forage low in bamboo and scrub beside the paths.",
    'blue-and-white-swallow': "Glossy dark blue above and white below. It catches insects in the air over the plazas and terraces in fluttery arcs.",
    'white-bellied-hummingbird': "Light green above and white below, with a nearly straight bill. It feeds at flowering shrubs in open, sunny edges.",
    'american-kestrel': "A small falcon. It hunts from a high perch, or hovers in place on fast wingbeats with its tail fanned before dropping on prey.",
    'andean-condor': "Rare here. It is on the sanctuary's species list, but birding tours that spent days at Machu Picchu reported condors only at other sites. It soars on flat wings with fingered tips and almost never flaps.",
    'actinote-negra': "An orange and black butterfly with a slow, conspicuous flight, read as a warning that it tastes bad.",
    'sunburst-satyr': "A dark butterfly of the cloud forest. Butterflies of its genus mostly sit on rocks with their wings closed and fly a short way when the sun comes out.",
    'madyes-swallowtail': "A dark swallowtail with a row of yellowish marks near the wing edges. Its caterpillars feed on pipevines."
  },
  cutouts: [
    {"id": "rufous-collared-sparrow", "slug": "rufous-collared-sparrow", "file": "machu-picchu/wildlife/birds/rufous-collared-sparrow/rufous-collared-sparrow-cutout.webp", "w": 177, "h": 147, "common": "Rufous-collared Sparrow", "sci": "Zonotrichia capensis", "taxon_id": 9183, "faces": "left", "pose": "standing", "license": "CC BY 4.0", "attribution": "(c) Christian Back, some rights reserved (CC BY)", "obs": "https://www.inaturalist.org/observations/102653921", "photo_id": 171647998, "ext": "jpg", "local": "gorrión de collar rufo", "taken": "0.0 km from the citadel"},
    {"id": "ochoa-whorltail-iguana", "slug": "ochoa-whorltail-iguana", "file": "machu-picchu/wildlife/reptiles-amphibians/ochoa-whorltail-iguana/ochoa-whorltail-iguana-cutout.webp", "w": 454, "h": 167, "common": "Ochoa Whorltail Iguana", "sci": "Stenocercus ochoai", "taxon_id": 39015, "faces": "right", "pose": "basking", "license": "CC BY 4.0", "attribution": "(c) Christian Back, some rights reserved (CC BY)", "obs": "https://www.inaturalist.org/observations/102654373", "photo_id": 317444464, "ext": "jpg", "taken": "0.2 km from the citadel"},
    {"id": "oxyrhopus-erdisii", "slug": "oxyrhopus-erdisii", "file": "machu-picchu/wildlife/reptiles-amphibians/oxyrhopus-erdisii/oxyrhopus-erdisii-cutout.webp", "w": 174, "h": 333, "common": "Oxyrhopus erdisii", "sci": "Oxyrhopus erdisii", "taxon_id": 29167, "faces": "front", "pose": "moving", "license": "CC BY 4.0", "attribution": "(c) Cynthia Su, some rights reserved (CC BY)", "obs": "https://www.inaturalist.org/observations/137577741", "photo_id": 234993990, "ext": "jpeg", "taken": "outside Machu Picchu"},
    {"id": "llama", "slug": "llama", "file": "machu-picchu/wildlife/mammals/llama/llama-cutout.webp", "w": 115, "h": 110, "common": "Llama", "sci": "Lama glama", "taxon_id": 121026, "faces": "right", "pose": "standing", "license": "CC BY 4.0", "attribution": "(c) Cris Lemes, some rights reserved (CC BY)", "obs": "https://www.inaturalist.org/observations/335247162", "photo_id": 608986849, "ext": "jpg", "local": "llama", "taken": "elsewhere in Peru"},
    {"id": "inca-wren", "slug": "inca-wren", "file": "machu-picchu/wildlife/birds/inca-wren/inca-wren-cutout.webp", "w": 252, "h": 165, "common": "Inca Wren", "sci": "Pheugopedius eisenmanni", "taxon_id": 144859, "faces": "left", "pose": "perched", "license": "CC0 1.0", "attribution": "no rights reserved", "obs": "https://www.inaturalist.org/observations/312220778", "photo_id": 563682116, "ext": "jpg", "local": "cucarachero inca", "taken": "0.3 km from the citadel"},
    {"id": "blue-and-white-swallow", "slug": "blue-and-white-swallow", "file": "machu-picchu/wildlife/birds/blue-and-white-swallow/blue-and-white-swallow-cutout.webp", "w": 119, "h": 125, "common": "Blue-and-white Swallow", "sci": "Pygochelidon cyanoleuca", "taxon_id": 68826, "faces": "left", "pose": "perched", "license": "CC BY 4.0", "attribution": "(c) Claude Kolwelter, some rights reserved (CC BY)", "obs": "https://www.inaturalist.org/observations/195577388", "photo_id": 344105906, "ext": "jpeg", "local": "golondrina azul y blanco", "taken": "1.2 km from the citadel"},
    {"id": "white-bellied-hummingbird", "slug": "white-bellied-hummingbird", "file": "machu-picchu/wildlife/birds/white-bellied-hummingbird/white-bellied-hummingbird-cutout.webp", "w": 245, "h": 256, "common": "White-bellied Hummingbird", "sci": "Elliotomyia chionogaster", "taxon_id": 1289637, "faces": "right", "pose": "perched", "license": "CC BY 4.0", "attribution": "(c) Andrew Campbell, some rights reserved (CC BY)", "obs": "https://www.inaturalist.org/observations/247563307", "photo_id": 442172550, "ext": "jpeg", "local": "colibrí de vientre blanco", "taken": "1.6 km from the citadel"},
    {"id": "american-kestrel", "slug": "american-kestrel", "file": "machu-picchu/wildlife/birds/american-kestrel/american-kestrel-cutout.webp", "w": 526, "h": 433, "common": "American Kestrel", "sci": "Falco sparverius", "taxon_id": 4665, "faces": "right", "pose": "flying", "license": "CC0 1.0", "attribution": "no rights reserved", "obs": "https://www.inaturalist.org/observations/359753263", "photo_id": 656413048, "ext": "jpg", "local": "cernícalo americano", "taken": "0.0 km from the citadel"},
    {"id": "andean-condor", "slug": "andean-condor", "file": "machu-picchu/wildlife/birds/andean-condor/andean-condor-cutout.webp", "w": 193, "h": 177, "common": "Andean Condor", "sci": "Vultur gryphus", "taxon_id": 4747, "faces": "front", "pose": "flying", "license": "CC0 1.0", "attribution": "no rights reserved", "obs": "https://www.inaturalist.org/observations/361550020", "photo_id": 659836110, "ext": "jpg", "local": "kuntur", "taken": "elsewhere in Peru"},
    {"id": "actinote-negra", "slug": "actinote-negra", "file": "machu-picchu/wildlife/invertebrates/actinote-negra/actinote-negra-cutout.webp", "w": 271, "h": 205, "common": "Actinote negra", "sci": "Actinote negra", "taxon_id": 462135, "faces": "front", "pose": "wings open", "license": "CC BY 4.0", "attribution": "(c) Christian Back, some rights reserved (CC BY)", "obs": "https://www.inaturalist.org/observations/102654581", "photo_id": 171648975, "ext": "jpg", "taken": "0.7 km from the citadel"},
    {"id": "sunburst-satyr", "slug": "sunburst-satyr", "file": "machu-picchu/wildlife/invertebrates/sunburst-satyr/sunburst-satyr-cutout.webp", "w": 192, "h": 377, "common": "Sunburst Satyr", "sci": "Pedaliodes hopfferi", "taxon_id": 577673, "faces": "front", "pose": "wings open", "license": "CC BY 4.0", "attribution": "(c) Jean Carlo Mari Fanton, some rights reserved (CC BY)", "obs": "https://www.inaturalist.org/observations/294219522", "photo_id": 529563172, "ext": "jpg", "taken": "0.4 km from the citadel"},
    {"id": "madyes-swallowtail", "slug": "madyes-swallowtail", "file": "machu-picchu/wildlife/invertebrates/madyes-swallowtail/madyes-swallowtail-cutout.webp", "w": 175, "h": 276, "common": "Madyes Swallowtail", "sci": "Battus madyes", "taxon_id": 633429, "faces": "front", "pose": "wings open", "license": "CC BY-SA 4.0", "attribution": "(c) Thibaud Aronson, some rights reserved (CC BY-SA)", "obs": "https://www.inaturalist.org/observations/325597388", "photo_id": 589535471, "ext": "jpg", "taken": "elsewhere in Peru"},
    {"id": "mountain-viscacha", "slug": "mountain-viscacha", "file": "places/machu-picchu/cutouts/mountain-viscacha-sitting.webp", "w": 473, "h": 560, "common": "Mountain Viscacha", "sci": "Lagidium viscacia", "taxon_id": 852334, "faces": "right", "pose": "sitting", "license": "CC0 1.0", "attribution": "no rights reserved", "obs": "https://www.inaturalist.org/observations/513733", "photo_id": 654254, "ext": "jpg", "local": "vizcacha", "taken": "0.2 km from the citadel"}
  ],
  // Viewpoints set up by looking at each panorama: cast entries are [heading, pitch, metres away] of where the animal's feet are.
  stations: [
    {"id": "plaza-overlook", "name": "Above the main plaza", "pano": "ZJFJVfpqqVgC7yLdCiN32g", "lat": -13.163314, "lng": -72.545551, "pov": [114, 0], "cast": [{"kind": "mountain-viscacha", "at": [87.5, -3.9, 3.6], "faces": "right"}, {"kind": "llama", "at": [111.8, -19, 70], "faces": "left"}, {"kind": "llama", "at": [116, -17.3, 82], "faces": "right"}, {"kind": "llama", "at": [108.5, -20.6, 62], "faces": "right"}]},
    {"id": "plaza-lawn-west-wall", "name": "Main plaza lawn below the big-stone wall", "pano": "LdX_i1MTNSbRzp4IHt0Nvg", "lat": -13.163418, "lng": -72.545199, "pov": [305, -7], "cast": [{"kind": "mountain-viscacha", "at": [273.2, 6.9, 9.3], "faces": "right"}, {"kind": "llama", "at": [317, -5.1, 21], "faces": "left"}, {"kind": "llama", "at": [324.1, -3.9, 26], "faces": "right"}, {"kind": "rufous-collared-sparrow", "at": [282.9, -22.9, 4.8], "faces": "right"}, {"kind": "rufous-collared-sparrow", "at": [290, -25.6, 4.4], "faces": "left"}]},
    {"id": "quarry-boulders", "name": "Quarry boulder field", "pano": "7ia6iOObTMCUTBYcb8e6yg", "lat": -13.163987, "lng": -72.545236, "pov": [215, -5], "cast": [{"kind": "mountain-viscacha", "at": [233.2, -5.3, 9], "faces": "left"}, {"kind": "mountain-viscacha", "at": [177.5, 5.1, 7], "faces": "right"}, {"kind": "ochoa-whorltail-iguana", "at": [253.7, -11.2, 3], "faces": "left"}, {"kind": "rufous-collared-sparrow", "at": [189.4, -20, 4.5], "faces": "right"}]}
  ]
});
