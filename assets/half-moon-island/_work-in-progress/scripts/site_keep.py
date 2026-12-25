# Read by site_plan.py. index: (pack folder, location slug or None, topic, what the photo shows, optional species slug)
F_WRECK = ('features/boat-wreck', 'The wooden boat wreck on the beach')
F_CAM = ('features/camara-station', 'Cámara Station (Argentina)')
F_BEACH = ('features/cobble-beach', 'Cobble beaches and raised gravel bars')
F_COVE = ('features/menguante-cove', 'Menguante Cove')
F_ROOK = ('features/penguin-rookeries', 'Chinstrap penguin rookeries on the rocky outcrops')
F_SEAL = ('features/seal-haul-outs', 'Seals hauled out on the beaches')
F_ROCK = ('features/rock-outcrops', 'Rock towers, outcrops and their lichens')
E_VIEW = ('environment/views-across-the-strait', 'The view across to the glaciers and peaks of Livingston and Greenwich Islands')
E_EARLY = ('environment/season-early-snow-cover', 'Snow cover early in the season (December)')
E_MID = ('environment/season-mid-melting-snow', 'Melting, stained snow patches in mid season (late January)')
E_LATE = ('environment/season-late-bare-rock-and-guano', 'Bare rock, cobbles and guano late in the season (February)')
E_ICE = ('environment/ice-and-sea', 'Icebergs, bergy bits, brash ice and glacier fronts')
E_SKY = ('environment/light-and-sky', 'Overcast polar light, fog, snowfall and the long summer dusk')
E_LAND = ('environment/landscape', 'The island as a whole and its wider setting')
def K(f, shows, sp=None, loc=None): return (f[0], loc, f[1], shows, sp)
KEEP = {
 0: K(F_WRECK, 'The wooden boat wreck on the grey cobble beach, with chinstrap penguins walking past, a rocky ridge with snow patches behind and red station huts on the skyline (December)'),
 1: K(F_WRECK, 'The boat wreck on the cobble beach of Menguante Cove, moss growing on its timbers, chinstrap penguins around it, orange-lichened rock outcrops behind and the glaciers of Livingston Island across the water (February, no snow on the beach)'),
 2: K(F_WRECK, 'The boat wreck with a line of chinstrap penguins in front, orange-lichened outcrops behind and the ice cap of Livingston Island across the strait'),
 3: K(F_WRECK, 'The boat wreck seen from the slope above the beach, with an expedition ship at anchor offshore and a snow-covered island beyond'),
 50: K(F_WRECK, 'The boat wreck on the cobbles with snow patches around it and a rocky hill with a hut on top behind'),
 57: K(F_WRECK, 'The boat wreck half buried in snow, with a second, collapsed hull behind it (early season)'),
 4: K(F_CAM, 'Cámara Station in falling snow: red huts and lattice radio masts on a snow-covered rise, cobbles in the foreground'),
 5: K(F_CAM, 'Wide panorama of Cámara Station in fog: red buildings, masts and snow banks along the shore'),
 6: K(F_CAM, 'View from high ground down to Cámara Station (small red buildings by the shore), a dark hill beyond and the glaciers of Livingston Island filling the background'),
 7: K(F_CAM, 'Cámara Station seen from the water: red buildings on a low neck of land, a dark rock tower to the left and low cloud on the mountains behind'),
 8: K(F_CAM, 'Cámara Station under fog, seen across snow patches and dark rock: red huts and masts fading into the cloud'),
 13: K(F_BEACH, 'The parallel raised gravel bars (old beach ridges) curving through snow, seen from above in fog'),
 15: K(F_BEACH, 'The landing beach in overcast light: dark cobbles, the boat wreck small at the right, an expedition ship offshore and snow slopes across the water'),
 16: K(F_BEACH, 'The cobble beach leading to a brown rock tower with a snow patch below it, visitors in red jackets for scale'),
 17: K(F_BEACH, 'The beach and the slope behind it seen from the water in light snowfall: snow patches, a seal on the shore and penguins dotted over the hillside'),
 18: K(F_BEACH, 'The upper cobble beach with the boat wreck in the middle distance, rock outcrops and bits of ice at the shore, under low cloud'),
 59: K(F_BEACH, 'Chinstrap penguins walking in a line along the cobble shore, snow down to the beach and orange-lichened rocks behind'),
 11: K(F_COVE, 'The grey cobble beach of Menguante Cove curving round the bay, Antarctic fur seals hauled out on it, orange-lichened rocks and snowy peaks behind (February)'),
 34: K(F_COVE, 'Surf breaking on the cobble shore with chinstrap penguins at the water\'s edge and snowy peaks across the water (labelled Greenwich Island by the photographer)'),
 12: K(F_ROOK, 'Chinstrap penguins on a rocky spur, the rock whitened with guano, above a small cove', 'chinstrap-penguin'),
 20: K(F_ROOK, 'Chinstrap penguin colony on bare, guano-stained ground with a jagged rock crest behind (February: no snow, chicks grown)', 'chinstrap-penguin'),
 21: K(F_ROOK, 'Chinstrap penguins on a snow bank among boulders, with the glacier front and peaks of Livingston Island across blue water', 'chinstrap-penguin'),
 23: K(F_ROOK, 'Chinstrap penguins, adults and grown chicks, on a guano-stained rise with the glaciers of Livingston Island behind', 'chinstrap-penguin'),
 24: K(F_ROOK, 'A chinstrap penguin chick moulting from grey down into juvenile plumage, standing among adults', 'chinstrap-penguin'),
 25: K(F_ROOK, 'Chinstrap chicks chasing an adult and begging for food', 'chinstrap-penguin'),
 26: K(F_ROOK, 'An adult chinstrap penguin feeding a large chick bill to bill, on stony ground', 'chinstrap-penguin'),
 28: K(F_ROOK, 'Two chinstrap penguins trumpeting with bills pointed at the sky and flippers out (the ecstatic display)', 'chinstrap-penguin'),
 36: K(F_ROOK, 'Chinstrap penguins nesting on angular grey-green scree: one standing, one lying on its nest', 'chinstrap-penguin'),
 69: K(F_ROOK, 'Two chinstrap penguins among boulders: one standing upright, one bending to the ground', 'chinstrap-penguin'),
 114: K(F_ROOK, 'The chinstrap colony covering a rocky ridge, seen across a gully with a stained snow patch in the bottom', 'chinstrap-penguin'),
 117: K(F_ROOK, 'A chinstrap penguin with a mud-stained belly standing on dark, blocky rock', 'chinstrap-penguin'),
 120: K(F_ROOK, 'Chinstrap penguins at their pebble nests on the cobbles: two lying on nests, one standing over them', 'chinstrap-penguin'),
 29: K(F_SEAL, 'Two Antarctic fur seals sparring chest to chest on the cobbles', 'antarctic-fur-seal'),
 74: K(F_SEAL, 'An Antarctic fur seal propped up on its fore flippers on the cobble beach, looking at the camera', 'antarctic-fur-seal'),
 31: K(F_ROCK, 'A red-brown, orange-lichened rock tower above a snow slope, with a line of chinstrap penguins walking along the snow'),
 32: K(F_ROCK, 'Two orange-lichened rock pinnacles framing a notch, with the peaks of Livingston Island in the gap'),
 42: K(F_ROCK, 'An orange-lichened rock tower rising out of snow, with the glaciers and peaks of Livingston Island across the strait'),
 102: K(F_ROCK, 'Dark, wet rock outcrops, stacks and boulders along the shore under heavy overcast'),
 123: K(F_ROCK, 'A snowy sheathbill standing on dark rock with patches of orange lichen', 'snowy-sheathbill'),
 124: K(F_ROCK, 'A skua with wings raised on top of a rock pinnacle covered in orange lichen (labelled South Polar Skua by the photographer; colours are heavily saturated)'),
 33: K(E_VIEW, 'The ice cap, glacier front and peaks of Burgas Peninsula, Livingston Island, across the strait, with the island\'s rocky shore and penguins in the foreground (clear weather)'),
 54: K(E_VIEW, 'From the cobble shore across the strait to the long ice cap of Livingston Island under a grey, layered sky'),
 65: K(E_VIEW, 'Glaciers and snow peaks of Livingston Island across the bay in low sun, the dark cobble shore in front'),
 101: K(E_VIEW, 'An inflatable boat crossing between ship and shore, with the island\'s low dark neck and the glacier slopes of Livingston Island behind'),
 79: K(E_VIEW, 'The blue-white ice cliff of a glacier front across the water, with ice calving from it'),
 40: K(E_EARLY, 'A snow slope in December with chinstrap penguins walking in file along their trodden path, a dark rock tower and the sea behind, under heavy overcast'),
 43: K(E_EARLY, 'Rock outcrops and wide snow patches early in the season, with ice-covered mountains across the water'),
 105: K(E_MID, 'Dark wet cobbles and rock pinnacles with a shrinking, stained snow patch; two visitors in yellow jackets and a skua overhead, under flat grey light'),
 109: K(E_MID, 'A snow bank stained green and yellow (snow algae and penguin guano is the likely cause; not confirmed) with penguins walking on it, the sea and a fog bank beyond'),
 116: K(E_MID, 'Visitors in yellow jackets on the stony flat beside a melting snow patch, a snow peak half hidden in cloud behind'),
 22: K(E_LATE, 'Chinstrap penguins scattered over bare stony ground above the sea, a rock stack on the shore behind (February: no snow)'),
 27: K(E_LATE, 'Moulting chinstrap penguins standing on bare cobbles with the strait and a glacier front behind (February)'),
 35: K(E_LATE, 'The island\'s crest in February: a red-brown rock knob, grey scree, a curved cobble beach and distant ice caps, no snow on the ground'),
 41: K(E_ICE, 'A small iceberg with chinstrap penguins standing on it, in dark water under a red-brown cliff'),
 48: K(E_ICE, 'Sculpted blue-white icebergs grounded in front of a dark, snow-streaked hill'),
 94: K(E_ICE, 'Small bergy bits in glittering grey water with mist-covered peaks behind'),
 58: K(E_SKY, 'Low dark rocks and islets on a flat calm, pale sea and sky merging in overcast light'),
 107: K(E_SKY, 'Rock pinnacles, a stained snow patch and dark boulders under heavy, even overcast'),
 75: K(E_SKY, 'Low sun breaking through mackerel cloud over the strait, with snow peaks and a dark headland (HDR-processed photo: contrast and colour are exaggerated)'),
 76: K(E_SKY, 'The long summer dusk: pale gold sky, grey sea, a snow dome and low dark rocks'),
 78: K(E_SKY, 'Dusk with layered cloud and a snow peak rising behind low dark islets'),
 80: K(E_SKY, 'A low snow-covered island and ice cap across dark water under a pink-grey evening sky'),
 88: K(E_SKY, 'Heavy layered cloud over grey water with low rocks on the horizon (HDR-processed photo: contrast is exaggerated)'),
 49: K(E_LAND, 'The whole crescent of Half Moon Island seen from high ground on Livingston Island, with Greenwich Island behind'),
 53: K(E_LAND, 'Looking out from a glacier on Livingston Island: crevassed snow and rock nunataks in front, the strait and islands beyond'),
 81: K(E_LAND, 'Wide view across the sea to distant snow-covered islands under a sheet of broken cloud (HDR-processed photo)'),
 90: K(E_LAND, 'A rocky headland of the island with offshore stacks, seen from the water under grey cloud (HDR-processed photo)'),
}
KEEP.update({
 30: K(F_SEAL, 'Antarctic fur seals hauled out on the cobble beach: several sitting upright along the ridge, two lying among pale boulders in front', 'antarctic-fur-seal'),
 70: K(F_ROOK, 'Chinstrap penguins standing on a rock pile above the water, with an expedition ship at anchor and a snow-streaked headland behind', 'chinstrap-penguin'),
 72: K(F_ROOK, 'Chinstrap penguins on the trampled nesting ground: pebbles, guano and moulted feathers underfoot', 'chinstrap-penguin'),
})
# ---- location slugs (references/research/place.json). Folder defaults, then photo-specific ones.
LOCATION_OF = {'features/boat-wreck': 'whaling-dory', 'features/camara-station': 'camara-station', 'features/penguin-rookeries': 'chinstrap-rookeries', 'features/menguante-cove': 'menguante-cove-shore',
               'features/cobble-beach': 'raised-cobble-beaches', 'environment/views-across-the-strait': 'livingston-island-backdrop'}
for _n, _loc in {15: 'landing-beach', 18: 'landing-beach', 31: 'eastern-tip', 32: 'eastern-tip', 42: 'eastern-tip', 49: 'site-overview', 101: 'menguante-cove-anchorage'}.items():
    _k = KEEP[_n]; KEEP[_n] = (_k[0], _loc, _k[2], _k[3], _k[4])
# wording made more careful after reading the place research
KEEP[0] = K(F_WRECK, 'The wooden boat wreck (a derelict whaling dory) on the grey cobble landing beach, with chinstrap penguins walking past, a rocky ridge with snow patches behind and small red structures on the skyline (December)')
KEEP[50] = K(F_WRECK, 'The boat wreck on the cobbles with snow patches around it and a rocky hill behind with a small structure on its top')
# ---- notes on individual images
CUT_NOTES.update({
 'weddell-seal/rolling': 'The tips of the hind flippers are cut off by the edge of the photo.',
 'imperial-shag/on-nest': 'The adult was standing over small chicks on its nest: the nest was removed by the cut and parts of two chicks remain in front of the belly, so the lower edge is ragged.',
 'antarctic-sun-starfish/top': 'The animal was being held in a gloved hand. The glove was removed with a colour threshold, so arms at the lower right may be incomplete.',
 'chinstrap-penguin/swimming': 'Low resolution (the original photo is small), and only the part of the bird above the water is shown.',
 'chinstrap-penguin/incubating': 'Lying on its nest among rocks: the underside is hidden by the nest, so the lower edge follows the rock.',
 'gentoo-penguin/swimming': 'Only the part of the bird above the water is shown.',
 'kelp-gull/swimming': 'Only the part of the bird above the water is shown. Low resolution.',
 'humpback-whale/fluke': 'A whale shows only part of itself above water: this is the tail raised before a dive, seen from behind.',
 'humpback-whale/surfacing': 'Only the back and dorsal fin, as seen when the whale surfaces.',
 'humpback-whale/breaching': 'The lower body and tail were still in the water and are not in the cutout.',
 'antarctic-minke-whale/surfacing': 'Only the back and dorsal fin, as seen when the whale surfaces. Low resolution.',
 'antarctic-minke-whale/lunging': 'Only the head and throat above the water; the lower edge is the waterline.',
 'blackfin-icefish/resting': 'Cut from the only openly licensed photo, an oblique underwater view taken by a remote camera: soft and low in contrast.',
 'salpa-thompsoni/chain': 'Photographed through the water surface, so the whole chain has a blue cast.',
 'pintado-petrel/sitting': 'A little snow remains along the lower edge.',
 'southern-fulmar/swimming': 'Low resolution (the bird was small in the photo).',
})
PHOTO_NOTES.update({
 'wildlife/fish/marbled-rockcod/marbled-rockcod-1.jpg': 'The only openly licensed photo: a caught fish lying on a measuring board on a boat, not a live animal in the water. No cutout was made from it.',
 'wildlife/fish/blackfin-icefish/blackfin-icefish-1.jpg': 'The only openly licensed photo: an oblique underwater view from a remote camera.',
 'wildlife/mammals/antarctic-minke-whale/antarctic-minke-whale-2.jpg': 'Shows the head of a lunging whale, not the whole animal.',
 'wildlife/invertebrates/eriopis-connexa/eriopis-connexa-1.jpg': 'Taken in South America. This ladybird is not part of the Antarctic fauna: see the research entry.',
})
