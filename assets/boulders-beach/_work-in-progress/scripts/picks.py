# Choices made by eye from the contact sheets in work/sheets/. Candidate numbers are 1-based positions in harvest.json 'candidates'.
PLANT_REFS = {
 'rooikrans-gall-midge': [3, 5, 6, 1], 'swartkops-spiderhead': [1, 2, 5, 6], 'sickleleaf-conebush': [4, 2, 5, 1], 'blackbeard-sugarbush': [5, 4, 6, 2],
 'coastal-camphorbush': [4, 1, 6, 3], 'blue-kunibush': [5, 3, 4, 6], 'blue-plumbago': [1, 3, 5, 2], 'bietou': [5, 2, 1, 6],
 'mile-a-minute-vine': [1, 3, 4, 5], 'cape-viooltjie': [1, 3, 5, 6], 'stephens-codium': [1, 2, 3, 6], 'western-coastal-wattle': [1, 5, 6, 3],
 'cape-honeysuckle': [2, 3, 4, 1], 'golden-wreath-wattle': [6, 5, 2, 3], 'tree-pincushion': [4, 5, 2, 1], 'strap-caulerpa': [6, 2, 4, 1],
 'african-boxthorn': [1, 3, 5, 6], 'hangertjies': [4, 3, 5, 1], 'wagon-tree': [1, 3, 2, 6], 'berry-heath': [1, 2, 4, 3],
 'peninsula-heath-complex': [1, 6, 5, 4], 'cone-stompie': [2, 3, 4, 6], 'common-pagoda': [6, 1, 2, 5], 'sea-bamboo': [1, 2, 4, 6],
 'longleaf-sargassum': [6, 2, 1, 4], 'multifan-zonaria': [3, 5, 2, 4], 'upright-wrack': [5, 1, 4, 2], 'deadmans-fingers': [1, 2, 3, 5],
 'port-jackson-gall-rust': [2, 5, 4, 6],
}

# ---- Animal cutouts: slug -> [(candidate, variant, pose, faces, note)]
# candidate: 1-based number on the contact sheet, or 'eN' = position N in the species photo pool (extra candidates). variant: '' (single subject) or 'group' (all sizeable subjects kept).
CUTOUTS = {}
# ---- Animal reference photos (candidate numbers). If absent: cutout sources first, then candidates from distinct observers.
ANIMAL_REFS = {}
# ---- Candidates that must not be used as automatic reference photos (dead animal, wrong subject, person, boat...)
BAD_REFS = {}
# ---- Notes on shipped reference photos: slug -> {candidate: note}
PHOTO_NOTES = {}

CUTOUTS['kelp-gull'] = [(9, '', 'standing', 'right', ''), (1, '', 'flying', 'right', ''), (10, '', 'swimming', 'left', 'Floating on the water; the body is cut at the waterline.')]
ANIMAL_REFS['kelp-gull'] = [9, 1, 10, 7]
PHOTO_NOTES['kelp-gull'] = {7: 'Juvenile (brown plumage).'}
CUTOUTS['cape-cormorant'] = [(7, '', 'standing', 'left', ''), (6, '', 'walking', 'right', ''), (9, '', 'group', 'front', 'Five birds standing together, facing various ways.')]
ANIMAL_REFS['cape-cormorant'] = [7, 6, 9, 10]

# ---- Pre-screening (CPU was heavily contended): all 12 candidate photos per species were viewed as raw contact sheets (work/sheets/raw-*.jpg)
# and only the candidates listed here (whole animal, clearly separated, as side-on as possible, different poses) were sent to background removal, in this order.
CUT_CHOICE = {
 'red-winged-starling': [4, 11, 12, 7], 'cape-wagtail': [9, 10, 11, 7], 'african-oystercatcher': [12, 4, 3], 'greater-crested-tern': [4, 12, 5, 8, 1, 2],
 'cape-robin-chat': [3, 11, 8, 7], 'speckled-pigeon': [7, 11, 12, 2], 'great-cormorant': [4, 11, 1, 3, 9], 'southern-double-collared-sunbird': [2, 3, 8, 6],
 'cape-sugarbird': [9, 5, 10, 11], 'egyptian-goose': [11, 6, 9, 1], 'karoo-prinia': [11, 6, 1, 7], 'hartlaubs-gull': [6, 11, 9, 3],
 'southern-boubou': [3, 7, 4, 1], 'crowned-cormorant': [6, 4, 5, 1], 'grey-heron': [9, 12, 1, 8, 3], 'cape-bulbul': [11, 5, 1, 4],
 'blacksmith-lapwing': [9, 2, 11, 4], 'cape-white-eye': [6, 4, 7], 'hadeda-ibis': [3, 8, 4, 6], 'rock-hyrax': [6, 9, 4, 7],
 'brown-fur-seal': [5, 12, 4, 9, 1], 'chacma-baboon': [3, 5, 6, 10], 'humpback-whale': [1, 2], 'cape-grey-mongoose': [6, 5, 11, 8],
 'cape-four-striped-grass-mouse': [3, 10, 1, 8], 'african-clawless-otter': [5], 'cape-porcupine': [4, 7], 'southern-rock-agama': [10, 9, 6, 5, 7],
 'marbled-leaf-toed-gecko': [1, 4, 3, 6], 'black-girdled-lizard': [11, 4, 7, 3], 'angulate-tortoise': [3, 8, 5, 4], 'common-slug-eater': [6, 11, 3, 2],
 'common-dwarf-gecko': [8, 5, 12], 'cape-skink': [6, 4, 9], 'red-sided-skink': [3, 4, 2, 12], 'hottentot-seabream': [4, 12, 2, 3],
 'super-klipfish': [2, 6, 10, 5], 'roman-seabream': [12, 11, 2, 5], 'speckled-klipfish': [4, 8, 2, 12], 'commafin-goby': [1, 4, 7, 2],
 'autumn-klipfish': [5, 1, 10, 11], 'cape-lappet': [7, 3, 10, 5], 'eastern-dotted-border': [4, 11, 1, 2], 'koppie-foam-grasshopper': [5, 9, 10, 2],
 'cape-autumn-widow': [8, 6, 3, 12], 'brown-tricolour-tiger-moth': [2, 9, 4, 1], 'western-honey-bee': [3, 9, 6, 11], 'cape-mountain-cockroach': [7, 5, 10, 9],
 'hairy-golden-orb-weaving-spider': [2, 5, 7, 6], 'cape-burrowing-scorpion': [7, 3, 6, 12], 'garden-locust': [4, 12, 8, 2], 'garden-acraea': [3, 12, 8, 9],
 'gasflame-nudibranch': [1, 6, 2, 9], 'spiny-starfish': [3, 6, 9, 12], 'cape-sea-urchin': [1, 5, 10, 3], 'false-plum-anemone': [8, 5, 4, 10],
 'black-nudibranch': [4, 3, 7, 2], 'common-octopus': [6, 11, 2, 9], 'crowned-nudibranch': [1, 5, 2, 6], 'common-featherstar': [2, 12, 7, 5],
}

# ---- Site photos taken from openly licensed iNaturalist observations of African penguins at the site (they show the place as well as the birds).
# (penguin pool index, topic folder, caption written from looking at the photo, note or None)
INAT_SITE = [
 (172, 'foxy-beach-boardwalks', 'Wooden boardwalk with post-and-rail fences running through the coastal bush, two penguins walking along it', None),
 (238, 'foxy-beach-boardwalks', 'Penguin sheltering in the shade behind the wooden rails of a boardwalk', None),
 (72, 'foxy-beach', 'Viewing platform full of visitors at the edge of the beach, penguins on the sand beyond and kelp wrack in the foreground', 'Visitors are visible on the platform.'),
 (27, 'foxy-beach', "Penguins standing and lying on white sand at the water's edge, clear turquoise shallows and dark granite boulders", None),
 (125, 'foxy-beach', 'The colony on the beach: penguins on the sand and around boulders, kelp beds showing at the surface offshore', None),
 (107, 'foxy-beach', 'Penguins gathered on the sand between large pale granite boulders, with a wooden stair or platform at the left', None),
 (76, 'foxy-beach', 'Wide view of the beach under a clear sky: white sand, scattered boulders, a few penguins and the mountains across False Bay', None),
 (136, 'artificial-nest-boxes', 'Penguin inside a dome-shaped artificial nest box set on the ground among the bush', None),
 (219, 'artificial-nest-boxes', 'Two half-cylinder artificial nest boxes in the shade under the bush', None),
 (214, 'penguin-nesting-areas', 'Nesting ground on the dune sand below the bush: adults, brown downy chicks and nest hollows ringed with twigs and dry kelp', None),
 (151, 'penguin-nesting-areas', 'Penguins resting and nesting on bare dune sand below the bush', None),
 (150, 'penguin-nesting-areas', 'Penguin standing in the low coastal bush above a sandy gully', None),
 (99, 'seaforth-beach', 'Post-and-rope fence at the Seaforth end of the colony with penguins on a granite slab beyond, under a dark overcast sky', None),
 (226, 'waters-edge-beach', "Two penguins beside the concrete piers of an old pipeline that crosses the sand at Water's Edge Beach, between Seaforth Beach and the visitor centre", "Water's Edge Beach has no entry in the place research; the name is from the observer's place label."),
 (227, 'waters-edge-beach', "Row of concrete piers running down the sand at Water's Edge Beach, with penguins and the bush behind", "Water's Edge Beach has no entry in the place research; the name is from the observer's place label."),
 (243, 'granite-boulders', 'Penguin standing on rounded orange-brown granite boulders with surf breaking behind', None),
 (111, 'granite-boulders', 'Stacked pale granite boulders at the shore with a small tree and a sign', None),
 (202, 'granite-boulders', 'Penguin standing in a narrow sandy gap between two tall boulders', 'Exact coordinates hidden by iNaturalist.'),
 (185, 'granite-boulders', 'Penguins scattered across a smooth, sloping granite slab at the waterline, kelp wrack on the sand below', None),
 (251, 'granite-boulders', 'Penguins resting on a smooth granite slab beside a rounded boulder', None),
 (109, 'burghers-walk', 'Rounded boulders, low bush and two penguins on a sandy path above the shore', "Filed under Burgher's Walk from the photo's coordinates (near Links Crescent, about 300 m south-east of the site centre); the observer did not name the walk."),
 (117, 'boulders-beach', 'Penguins coming ashore through the wash between boulders in low sun, small surf and kelp behind', None),
 (184, 'false-bay', 'View across False Bay from the bush above the colony: granite slabs, a viewing platform at the left and the mountains across the bay', None),
 (261, 'false-bay', 'Wind-ruffled blue water, small surf on low rocks with penguins, and the mountains across False Bay in haze', 'Taken about 1.5 km north-west of the colony.'),
 (8, 'surf-and-kelp', 'Penguins and a gull on a wave-washed granite slab with surf breaking behind', None),
 (245, 'sea-haze-and-cloud', 'Hazy air over the nesting dune: the colony on the sand with the bush fading into haze behind', 'The haze may be sea mist or wind-blown sand; the photo does not show which.'),
 (16, 'sea-haze-and-cloud', 'Grey overcast day: flat sea, granite slabs with penguins and coastal bush in the foreground', None),
 (188, 'light', 'Penguin on a boulder in low sun, light breaking through cloud over False Bay', None),
 (189, 'light', 'Lichen-covered boulder above the bay under a pink sky at dusk or dawn', None),
]

CUTOUTS['african-penguin'] = [
 ('e161', '', 'standing', 'right', ''),
 (28, '', 'standing-alt', 'left', ''),
 (26, '', 'standing-front', 'front', ''),
 (41, '', 'standing-back', 'back', 'Seen from behind with the head turned to the right.'),
 ('e191', '', 'walking', 'right', ''),
 ('e221', '', 'striding', 'left', 'Mid-stride, leaning forward. A small patch of background remains between the feet.'),
 (4, '', 'walking-front', 'front', 'Flippers held out; a faint reflection on wet sand remains under the feet.'),
 ('e4', '', 'flippers-spread', 'front', 'Standing in the shallows with both flippers stretched out sideways.'),
 ('e93', '', 'lying', 'right', 'Lying on the belly.'),
 ('e254', '', 'lying-alt', 'left', 'Lying on the belly.'),
 ('e152', '', 'resting', 'right', 'Lying with the head raised, three-quarter view.'),
 ('e140', '', 'swimming', 'left', 'Swimming at the surface; the body is cut at the waterline.'),
 ('e253', '', 'swimming-head-up', 'right', 'Swimming at the surface with the head raised; the body is cut at the waterline.'),
 (5, '', 'group', 'back', 'About ten birds walking away in a loose bunch.'),
 ('e164', '', 'group-of-three', 'front', 'Three birds walking toward the viewer.'),
 ('e248', '', 'pair', 'front', 'Two birds side by side, one facing the viewer and one seen from behind.'),
 (66, '', 'pair-walking', 'left', ''),
 (65, '', 'braying', 'left', 'Adult braying with the bill wide open, beside a juvenile.'),
 (38, '', 'scratching', 'right', 'Leaning forward and scratching its head with a foot.'),
 ('e175', '', 'juvenile-standing', 'front', 'Juvenile: grey-blue above, no chest band.'),
 ('e153', '', 'juvenile-walking', 'left', 'Juvenile: no chest band or face stripe yet.'),
 ('e141', '', 'chick-lying', 'left', 'Downy chick.'),
 ('e229', '', 'chicks', 'right', 'Two large downy chicks side by side.'),
 (42, '', 'adult-with-chicks', 'right', 'Adult with two large downy chicks begging.'),
]
ANIMAL_REFS['african-penguin'] = ['e161', 'e140', 'e93', 5]

# ---- chosen after viewing sheets c-02, c-03, d-01..d-05, e-1, e-2 (first rounds); later rounds may add to or replace these (see end of file)
CUTOUTS.update({
 'red-winged-starling': [(12, '', 'standing', 'left', ''), (7, '', 'calling', 'right', 'Bill open.'), (4, '', 'crouching', 'left', 'Shows the orange wing patch.')],
 'cape-wagtail': [(11, '', 'standing', 'left', ''), (10, '', 'walking', 'left', '')],
 'african-oystercatcher': [(1, '', 'standing', 'left', 'Standing on one leg.'), (12, '', 'foraging', 'left', 'Head down, probing.'), (3, '', 'resting', 'left', 'Sitting with legs folded.')],
 'greater-crested-tern': [(4, '', 'flying', 'right', ''), (1, '', 'standing', 'right', 'Small in the source photo.'), (6, '', 'group', 'left', 'A tight roosting flock.')],
 'cape-robin-chat': [(3, '', 'standing', 'left', ''), (11, '', 'tail-cocked', 'right', '')],
 'speckled-pigeon': [(7, '', 'standing', 'left', '')],
 'great-cormorant': [(4, '', 'standing', 'left', ''), (11, '', 'wings-spread', 'front', 'Wing-drying pose; small in the source photo.')],
 'southern-double-collared-sunbird': [(3, '', 'perched', 'left', 'Male.'), (2, '', 'singing', 'right', 'Male with bill open; the twig it grips is included.')],
 'cape-sugarbird': [(5, '', 'perched', 'left', ''), (9, '', 'perched-long-tail', 'left', 'Male with full tail streamers.')],
 'egyptian-goose': [(11, '', 'standing', 'left', ''), (6, '', 'grazing', 'left', 'Head down.')],
 'karoo-prinia': [(11, '', 'perched', 'left', ''), (6, '', 'singing', 'left', 'Backlit and dark.')],
 'hartlaubs-gull': [(6, '', 'standing', 'left', '')],
 'southern-boubou': [(7, '', 'perched', 'left', ''), (3, '', 'perched-upright', 'left', '')],
 'crowned-cormorant': [(6, '', 'standing', 'right', ''), (4, '', 'wings-spread', 'right', 'Wing-drying pose.')],
 'grey-heron': [(12, '', 'standing', 'left', ''), (9, '', 'walking', 'right', 'Wading: the feet are below the waterline and not shown.')],
 'cape-bulbul': [(11, '', 'standing', 'right', 'On the ground, head turned.')],
 'blacksmith-lapwing': [(2, '', 'walking', 'left', '')],
 'cape-white-eye': [(6, '', 'perched', 'left', ''), (4, '', 'perched-front', 'front', '')],
 'hadeda-ibis': [(3, '', 'walking', 'right', ''), (8, '', 'foraging', 'right', 'Head down, probing.')],
 'rock-hyrax': [(6, '', 'sitting', 'left', '')],
 'brown-fur-seal': [(5, '', 'sitting-up', 'right', 'Hauled out on rock, chest raised.'), (12, '', 'head-raised', 'left', 'Hauled out on rock.')],
 'chacma-baboon': [(5, '', 'sitting', 'right', 'Sitting and eating.')],
 'cape-grey-mongoose': [(6, '', 'walking', 'right', 'Some grass remains around the feet and tail.')],
 'cape-four-striped-grass-mouse': [(3, '', 'standing', 'left', ''), (10, '', 'crouching', 'right', '')],
 'african-clawless-otter': [(5, '', 'walking', 'left', 'The legs are hidden by grass in the source photo, so the lower edge follows the grass line.')],
 'marbled-leaf-toed-gecko': [(1, '', 'sprawled', 'top', 'Seen from above on a wall.'), (4, '', 'side-view', 'right', 'The tail tip is cut by the photo edge.')],
 'black-girdled-lizard': [(4, '', 'basking', 'top', 'Seen from above.'), (11, '', 'head-up', 'right', 'Front legs braced; the tail is hidden behind the rock.')],
 'angulate-tortoise': [(3, '', 'walking', 'right', ''), (8, '', 'walking-alt', 'left', '')],
 'common-slug-eater': [(6, '', 'coiled', 'left', ''), (11, '', 'coiled-alt', 'front', 'Coiled in a loose knot.')],
 'common-dwarf-gecko': [(8, '', 'climbing', 'right', 'Seen from above on a wall.')],
 'cape-skink': [(4, '', 'basking', 'left', ''), (6, '', 'head-on', 'left', 'Three-quarter front view.')],
 'red-sided-skink': [(3, '', 'basking', 'right', '')],
 'hottentot-seabream': [(4, '', 'swimming', 'left', 'Underwater photo.'), (12, '', 'swimming-alt', 'right', 'Underwater photo with a blue-green cast.')],
 'super-klipfish': [(2, '', 'swimming', 'right', 'Underwater photo; orange individual.'), (6, '', 'resting', 'right', 'Underwater photo; mottled individual.')],
 'roman-seabream': [(11, '', 'swimming', 'right', 'Underwater photo.')],
 'commafin-goby': [(1, '', 'resting', 'right', 'Underwater photo; soft edges.')],
 'cape-lappet': [(3, '', 'caterpillar', 'left', 'The caterpillar, not the adult moth.')],
 'eastern-dotted-border': [(4, '', 'wings-closed', 'left', ''), (11, '', 'wings-closed-alt', 'left', '')],
 'koppie-foam-grasshopper': [(5, '', 'from-above', 'top', ''), (9, '', 'climbing', 'top', 'On a stem, head up.')],
 'cape-autumn-widow': [(6, '', 'wings-closed', 'left', ''), (8, '', 'wings-open', 'top', 'Seen from above.')],
 'brown-tricolour-tiger-moth': [(2, '', 'adult', 'top', 'Moth at rest, seen from above.'), (9, '', 'caterpillar', 'left', '')],
 'western-honey-bee': [(3, '', 'standing', 'right', ''), (9, '', 'flying', 'right', 'Wings blurred by motion.')],
 'cape-mountain-cockroach': [(5, '', 'walking', 'right', 'Wingless female.'), (7, '', 'from-above', 'top', 'Wingless female.')],
 'hairy-golden-orb-weaving-spider': [(2, '', 'legs-spread', 'front', '')],
 'cape-burrowing-scorpion': [(7, '', 'walking', 'left', ''), (3, '', 'from-above', 'top', '')],
 'garden-locust': [(4, '', 'perched', 'right', '')],
 'garden-acraea': [(3, '', 'wings-half-open', 'left', ''), (12, '', 'wings-spread', 'top', '')],
 'gasflame-nudibranch': [(1, '', 'crawling', 'right', 'Underwater photo.'), (6, '', 'crawling-alt', 'left', 'Underwater photo.')],
 'spiny-starfish': [(3, '', 'from-above', 'top', ''), (6, '', 'from-above-alt', 'top', 'Pink individual.')],
 'cape-sea-urchin': [(1, '', 'from-above', 'top', 'Carrying shell fragments on its spines.'), (5, '', 'side-view', 'front', '')],
 'false-plum-anemone': [(5, '', 'open', 'top', 'Orange individual with tentacles spread.'), (8, '', 'open-alt', 'front', 'Pale individual.')],
 'black-nudibranch': [(3, '', 'crawling', 'right', 'Underwater photo.')],
 'common-octopus': [(11, '', 'resting', 'front', 'Camouflaged, arms tucked under; eyes visible.')],
 'crowned-nudibranch': [(1, '', 'crawling', 'left', 'Underwater photo.'), (5, '', 'crawling-alt', 'right', 'Underwater photo.')],
 'common-featherstar': [(2, '', 'arms-curled', 'front', 'Underwater photo; a little rock remains at the edge.')],
})

# ---- reference photos for animals, chosen on the raw candidate sheets (work/sheets/raw-*.jpg); cutout sources first where they exist
ANIMAL_REFS.update({
 'red-winged-starling': [12, 7, 4, 11], 'cape-wagtail': [11, 10, 9, 1], 'african-oystercatcher': [1, 12, 3, 4], 'greater-crested-tern': [4, 1, 6, 5],
 'cape-robin-chat': [3, 11, 8, 7], 'speckled-pigeon': [7, 11, 12, 4], 'great-cormorant': [4, 11, 3, 9], 'southern-double-collared-sunbird': [3, 2, 8, 6],
 'cape-sugarbird': [5, 9, 2, 10], 'egyptian-goose': [11, 6, 9, 4], 'karoo-prinia': [11, 6, 1, 7], 'hartlaubs-gull': [6, 9, 3, 7],
 'southern-boubou': [7, 3, 1, 4], 'crowned-cormorant': [6, 4, 5, 1], 'grey-heron': [12, 9, 1, 3], 'cape-bulbul': [11, 5, 1, 4],
 'blacksmith-lapwing': [2, 9, 11, 3], 'cape-white-eye': [6, 4, 7, 2], 'hadeda-ibis': [3, 8, 4, 1], 'rock-hyrax': [6, 9, 4, 12],
 'brown-fur-seal': [5, 12, 4, 1], 'chacma-baboon': [5, 3, 10, 1], 'humpback-whale': [1, 2, 7, 8], 'cape-grey-mongoose': [6, 5, 8, 11],
 'cape-four-striped-grass-mouse': [3, 10, 1, 2], 'african-clawless-otter': [5, 12, 8], 'cape-porcupine': [4, 12, 10, 7], 'southern-rock-agama': [6, 10, 7, 9],
 'marbled-leaf-toed-gecko': [1, 4, 3, 6], 'black-girdled-lizard': [4, 11, 7, 3], 'angulate-tortoise': [3, 8, 5, 2], 'common-slug-eater': [6, 11, 3, 2],
 'common-dwarf-gecko': [8, 5, 12, 1], 'cape-skink': [4, 6, 9, 8], 'red-sided-skink': [3, 4, 2, 6], 'hottentot-seabream': [4, 12, 1, 5],
 'super-klipfish': [2, 6, 1, 10], 'roman-seabream': [11, 12, 5, 9], 'speckled-klipfish': [4, 8, 11, 12], 'commafin-goby': [1, 4, 7, 2],
 'autumn-klipfish': [5, 1, 10, 3], 'cape-lappet': [3, 7, 2, 8], 'eastern-dotted-border': [4, 11, 1, 2], 'koppie-foam-grasshopper': [5, 9, 2, 10],
 'cape-autumn-widow': [6, 8, 3, 1], 'brown-tricolour-tiger-moth': [2, 9, 4, 1], 'western-honey-bee': [3, 9, 1, 6], 'cape-mountain-cockroach': [5, 7, 1, 10],
 'hairy-golden-orb-weaving-spider': [2, 5, 1, 3], 'cape-burrowing-scorpion': [7, 3, 6, 12], 'garden-locust': [4, 1, 12, 8], 'garden-acraea': [3, 12, 8, 1],
 'gasflame-nudibranch': [1, 6, 2, 10], 'spiny-starfish': [3, 6, 9, 12], 'cape-sea-urchin': [1, 5, 10, 4], 'false-plum-anemone': [5, 8, 2, 10],
 'black-nudibranch': [3, 4, 2, 8], 'common-octopus': [11, 2, 6, 8], 'crowned-nudibranch': [1, 5, 2, 6], 'common-featherstar': [2, 12, 5, 6],
})
PHOTO_NOTES.update({
 'african-clawless-otter': {12: 'Night camera-trap frame (infrared).', 8: 'Footprint in sand, not the animal.'},
 'cape-porcupine': {4: 'Night photo with flash.', 12: 'Night camera-trap frame (infrared).', 10: 'Shed quills, not the animal.', 7: 'Night photo; the animal is partly hidden by plants.'},
 'humpback-whale': {1: 'Back and dorsal fin at the surface.', 2: 'Back at the surface.', 7: 'Distant blow.', 8: 'Surfacing beside a harbour wall.'},
 'brown-fur-seal': {1: 'A group hauled out on a rock.', 4: 'Underwater photo.'},
 'cape-lappet': {3: 'Caterpillar.', 7: 'Caterpillar.', 2: 'Caterpillar, close-up of the hair tufts.', 8: 'Caterpillars clustered on a branch.'},
 'cape-autumn-widow': {1: 'Caterpillar.'},
 'brown-tricolour-tiger-moth': {9: 'Caterpillar.', 1: 'Caterpillar.'},
 'hottentot-seabream': {5: 'A shoal in open water.', 1: 'Fish in the kelp forest, with a sea urchin on the rock.'},
 'cape-robin-chat': {},
})

# ---- additions and replacements after sheets f-1, f-2
CUTOUTS.update({
 'speckled-pigeon': [(7, '', 'standing', 'left', ''), (2, '', 'foraging', 'left', 'Head down, pecking.'), (12, '', 'flying', 'front', 'Braking to land, wings and tail spread.')],
 'southern-double-collared-sunbird': [(3, '', 'perched', 'left', 'Male.'), (2, '', 'singing', 'right', 'Male with bill open; the twig it grips is included.'), (8, '', 'perched-front', 'front', 'Male showing the red chest band; the twig it grips is included.')],
 'cape-sugarbird': [(5, '', 'perched', 'left', ''), (9, '', 'perched-long-tail', 'left', 'Male with full tail streamers.'), (10, '', 'flying', 'left', 'Male in flight; wings blurred by motion.')],
 'egyptian-goose': [(11, '', 'standing', 'left', ''), (6, '', 'grazing', 'left', 'Head down.'), (1, '', 'standing-front', 'front', 'Backlit.')],
 'hartlaubs-gull': [(6, '', 'standing', 'left', ''), (9, '', 'walking', 'left', ''), (3, '', 'standing-alt', 'right', '')],
 'grey-heron': [(12, '', 'standing', 'left', ''), (9, '', 'walking', 'right', 'Wading: the feet are below the waterline and not shown.'), (8, '', 'flying', 'left', 'Dark, backlit bird in flight.')],
 'cape-bulbul': [(11, '', 'standing', 'right', 'On the ground, head turned.'), (1, '', 'perched', 'right', 'Backlit and dark.')],
 'blacksmith-lapwing': [(2, '', 'walking', 'left', ''), (11, '', 'flying', 'left', ''), (4, '', 'chick-running', 'right', 'Downy chick.')],
 'hadeda-ibis': [(3, '', 'walking', 'right', ''), (8, '', 'foraging', 'right', 'Head down, probing.'), (4, '', 'flying', 'front', 'Seen from below with wings spread.')],
 'rock-hyrax': [(6, '', 'sitting', 'left', ''), (4, '', 'pair-huddled', 'front', 'Two animals pressed together.')],
 'brown-fur-seal': [(5, '', 'sitting-up', 'right', 'Hauled out on rock, chest raised.'), (9, '', 'lying', 'right', 'Hauled out on rock.'), (4, '', 'swimming', 'right', 'Underwater photo with a blue cast.')],
 'chacma-baboon': [(5, '', 'sitting', 'right', 'Sitting and eating.'), (10, '', 'walking', 'left', 'Backlit: almost a silhouette.')],
 'cape-grey-mongoose': [(6, '', 'walking', 'right', 'Some grass remains around the feet and tail.'), (11, '', 'pair', 'left', 'Two animals, one sitting up.')],
 'cape-four-striped-grass-mouse': [(3, '', 'standing', 'left', ''), (10, '', 'crouching', 'right', ''), (8, '', 'tail-out', 'left', 'Shows the full tail.')],
 'southern-rock-agama': [(6, '', 'basking', 'left', ''), (5, '', 'from-above', 'top', '')],
 'marbled-leaf-toed-gecko': [(1, '', 'sprawled', 'top', 'Seen from above on a wall.'), (6, '', 'side-view', 'left', '')],
 'black-girdled-lizard': [(4, '', 'basking', 'top', 'Seen from above.'), (7, '', 'alert', 'left', 'Head raised on a rock.'), (3, '', 'head-on', 'front', '')],
 'angulate-tortoise': [(3, '', 'walking', 'right', ''), (4, '', 'walking-alt', 'left', ''), (5, '', 'three-quarter', 'left', 'Walking toward the viewer.')],
 'common-dwarf-gecko': [(8, '', 'climbing', 'right', 'Seen from above on a wall.'), (12, '', 'from-above', 'top', 'Head down on a trunk.')],
 'cape-skink': [(9, '', 'basking', 'left', ''), (4, '', 'curled', 'left', ''), (6, '', 'head-on', 'left', 'Three-quarter front view.')],
 'red-sided-skink': [(3, '', 'basking', 'right', ''), (12, '', 'from-above', 'top', '')],
 'super-klipfish': [(2, '', 'swimming', 'right', 'Underwater photo; orange individual.'), (6, '', 'resting', 'right', 'Underwater photo; mottled individual.'), (10, '', 'side-view', 'right', 'Underwater photo; olive individual; the tail tip is at the photo edge.')],
})
CUTOUTS['common-slug-eater'] = [(6, '', 'coiled', 'left', ''), (11, '', 'coiled-alt', 'front', 'Coiled in a loose knot.'), (3, '', 'stretched', 'right', 'Moving in a shallow S.')]
