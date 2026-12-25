"""Hand-made choices from the contact sheets. Numbers are the #index on the sheet (1-based position in harvest candidates).
cut = (index, pose, faces, optional note). refs = reference photos (cutout sources are added automatically, max 4 in total)."""
import json
P = {}
def sp(slug, refs, cut=(), notes=None, photo_notes=None):
    P[slug] = {'refs': refs, 'cutouts': [dict(n=c[0], pose=c[1], faces=c[2], **({'note': c[3]} if len(c) > 3 and c[3] else {})) for c in cut]}
    if notes: P[slug]['notes'] = notes
    if photo_notes: P[slug]['photo_notes'] = {str(k): v for k, v in photo_notes.items()}

# ---- birds
sp('mallard', [9, 6, 1, 2], [(9, 'swimming', 'right', 'Adult male (drake).'), (6, 'standing', 'left', 'Female.'), (1, 'resting', 'left', 'Female, three-quarter view.')])
sp('common-chaffinch', [8, 2, 5, 14], [(8, 'perched', 'right', 'Adult male, legs hidden.'), (2, 'standing', 'left')])
sp('common-merganser', [2, 1, 5, 4], [(2, 'swimming', 'right', 'Female carrying and leading ducklings; the cutout includes the ducklings.'), (1, 'resting', 'right', 'Female.')], notes='No adult male among the openly licensed candidates.')
sp('european-robin', [11, 10, 8, 1], [(11, 'standing', 'right'), (10, 'front', 'front', 'Perched, breast to the camera.')])

sp('great-tit', [6, 14, 11, 1], [(6, 'standing', 'right', 'A sliver of the perch remains under the tail.')])
sp('eurasian-nuthatch', [10, 7, 5, 14], [(10, 'standing', 'left'), (7, 'foraging', 'right', 'Leaning forward.'), (5, 'climbing-head-down', 'right', 'Seen from above and behind, head pointing down: the typical trunk-climbing posture. Rotate to fit the trunk.')])
sp('eurasian-blackbird', [3, 9, 6, 13], [(3, 'standing', 'right', 'Adult male.'), (9, 'perched', 'left', 'Female.'), (6, 'standing-juvenile', 'right', 'Spotted juvenile.')])
sp('song-thrush', [10, 7, 5, 14], [(10, 'standing', 'left'), (7, 'alert', 'right', 'Upright posture.'), (5, 'front', 'front')])
sp('grey-heron', [4, 10, 5, 3], [(4, 'standing', 'right'), (10, 'taking-off', 'right', 'Wings raised, legs trailing.'), (5, 'flying', 'right', 'Wings on the downstroke.')])
sp('eurasian-jay', [11, 12, 6, 14], [(11, 'standing', 'right'), (12, 'perched-rear-view', 'right', 'Seen from behind, head turned right.')])

sp('grey-wagtail', [12, 3, 9, 10], [(12, 'standing', 'right', 'Breeding male.'), (3, 'perched', 'right', 'Crouched, legs partly hidden.'), (9, 'walking', 'right')])
sp('eurasian-blackcap', [11, 7, 14, 3], [(11, 'perched', 'right', 'Male (black cap). A fragment of the perch remains at the feet.'), (7, 'perched-rear-view', 'right', 'Female (brown cap), seen from behind.')])
sp('black-redstart', [12, 7, 8, 1], [(12, 'standing', 'right', 'Adult male.'), (7, 'perched', 'left', 'Female or immature.'), (8, 'singing', 'left', 'Bill open, body angled upward.')])
sp('marsh-tit', [3, 1, 14, 13], [(3, 'perched', 'left', 'A stub of the perch remains under the feet.'), (1, 'foraging', 'right', 'Head down.')])

sp('white-throated-dipper', [11, 7, 2, 10], [(11, 'standing', 'right'), (7, 'standing-upright', 'right', 'Breast forward, as when bobbing on a rock.')])
sp('barn-swallow', [4, 5, 14, 11], [(4, 'flying', 'left', 'Seen from slightly below, wings swept.'), (5, 'perched', 'right', 'Close view; feet and tail streamers are not visible.')])
sp('rock-pigeon', [10, 12, 3, 1], [(10, 'walking', 'right'), (12, 'crouched', 'right'), (3, 'standing', 'left', 'Dark bird, head turned.')])
sp('white-wagtail', [11, 10, 12, 9], [(11, 'standing', 'right', 'Grey first-year bird.'), (10, 'walking', 'right', 'Adult; legs blurred by movement.'), (12, 'front', 'front', 'Carrying food in the bill.')])
sp('great-cormorant', [7, 8, 9, 14], [(7, 'wing-drying', 'front', 'Wings spread, perched; a short piece of the perch remains under the feet.')], notes='No openly licensed photo from within 8 km. Swimming birds did not separate from the water, so there is no swimming cutout; photo 3 shows the swimming posture.')
sp('red-backed-shrike', [9, 1, 10, 13], [(9, 'perched', 'left', 'Adult male, seen partly from behind.')], notes='No openly licensed photo from within 8 km.')

sp('spotted-flycatcher', [8, 3, 5, 2], [(8, 'standing', 'left', 'On the ground.'), (3, 'perched', 'right'), (5, 'perched-upright', 'left', 'Upright, tail down: the usual look-out posture.')])
sp('collared-flycatcher', [7, 1, 2, 13], [(7, 'perched', 'right', 'Adult male, seen partly from behind.'), (1, 'perched', 'left', 'Female.'), (2, 'standing-juvenile', 'left', 'Spotted juvenile.')])

# ---- fish
sp('european-chub', [8, 3, 2, 4], [(8, 'swimming', 'right', 'Underwater side view; the green cast is the lake water.'), (3, 'swimming-seen-from-above', 'right', 'Seen from above through the water, head toward the upper right.'), (2, 'swimming-seen-from-above', 'left', 'Seen from above through the water; soft detail.')],
   notes='All four photos were taken at Plitvice. Photo 4 shows a shoal over the tufa bed.')
sp('northern-pike', [3, 8, 1, 6], [(3, 'swimming', 'right', 'Underwater side view; the green cast is the lake water.'), (8, 'swimming-seen-from-above', 'right', 'In shallow water, seen obliquely from above.')])
sp('common-rudd', [1, 5, 2, 11], [(1, 'swimming', 'right', 'Underwater side view; the green cast hides the red fins.'), (5, 'swimming-seen-from-above', 'right', 'In shallow water, seen from above.')],
   notes='Photo 4 (elsewhere in the range) shows the red fins from above more clearly than the local photos.')
sp('balkan-italic-minnow', [11, 8, 2, 5], [(11, 'swimming', 'left', 'Underwater side view.'), (8, 'swimming-seen-from-above', 'right', 'Seen from above in a shallow stream.')],
   notes='Photos 3 and 4 show shoals at Plitvice seen from above.')
sp('rainbow-trout', [14, 12, 10, 7], [(14, 'swimming', 'right', 'Underwater side view.'), (12, 'swimming-seen-from-above', 'left', 'Seen from above; the pink flank band shows.')], notes='No openly licensed photo from within 8 km.')
sp('brown-trout', [12, 5, 4, 2], [(12, 'swimming', 'right', 'Live fish in shallow water, seen obliquely from above.'), (5, 'side-view', 'right', 'A caught fish laid on the ground: a true side profile for pattern and fins, not a living posture.')], notes='No openly licensed photo from within 8 km.')

# ---- reptiles and amphibians
sp('tessellated-water-snake', [9, 10, 6, 3], [(9, 'crawling', 'right', 'Stretched in S-curves on rock.')], notes='Photo 2 shows a snake swallowing a fish; photos 3 and 4 show swimming. Swimming snakes did not separate cleanly from the water.')

sp('fire-salamander', [3, 14, 4, 2], [(3, 'walking', 'left'), (14, 'seen-from-above', 'right', 'Body curved, seen from above.')])
sp('green-lizard', [12, 6, 1, 5], [], notes='No usable cutout: in every candidate the lizard was partly hidden by vegetation, cut by the frame or lying against a second animal. Photo 1 is a close view of a male, photo 2 a male and female together.')
sp('european-toad', [2, 8, 12, 13], [(2, 'sitting', 'left'), (8, 'swimming-seen-from-above', 'right', 'Legs trailing, seen from above through shallow water.'), (12, 'walking', 'right', 'Small dark animal, probably a juvenile.')])
sp('grass-snake', [4, 9, 3, 8], [(4, 'swimming', 'left', 'At the water surface, head raised; the end of the tail is cut by the photo edge.'), (9, 'coiled', 'left', 'Head raised, yellow collar showing; part of the body is outside the frame.')])
sp('marsh-frog', [7, 12, 10, 2], [(7, 'sitting', 'right'), (12, 'swimming', 'right', 'Legs extended in mid-stroke; small in the source photo.'), (10, 'seen-from-above', 'left', 'Sitting in shallow water, seen from above and behind.')])
sp('common-wall-lizard', [5, 14, 1, 6], [(5, 'basking', 'right', 'Flat on rock, seen from above and to the side.'), (14, 'crawling', 'left')])
sp('common-slowworm', [9, 2, 8, 3], [(9, 'crawling', 'right', 'S-curves, whole animal.'), (2, 'crawling', 'left', 'The tail runs out of the photo.'), (8, 'stretched', 'right', 'Slender reddish animal, probably young.')])

# ---- insects
sp('beautiful-demoiselle', [10, 1, 7, 9], [(10, 'perched', 'right', 'Male, wings closed over the back.'), (1, 'perched', 'left', 'Female, bronze wings.'), (7, 'perched-seen-from-above', 'left', 'Metallic green animal with clear greenish wings, seen from above.')])

# ---- plants, fungi and lichens (reference photos only)
sp('european-cyclamen', [2, 1, 5, 7])
sp('smokebush', [8, 4, 6, 1])
sp('harts-tongue-fern', [3, 7, 1, 6])
sp('european-beech', [2, 4, 7, 6])
sp('spring-heath', [4, 3, 2, 8])
sp('european-mistletoe', [5, 4, 1, 8])
sp('swamp-sawgrass', [4, 5, 2, 8])
sp('hemp-agrimony', [2, 4, 1, 3])
sp('maidenhair-spleenwort', [4, 3, 7, 5])
sp('yellow-thistle', [7, 5, 4, 3])
sp('bastard-balm', [7, 4, 3, 5])
sp('balm-leaved-archangel', [6, 8, 1, 5])
sp('perennial-honesty', [2, 6, 5, 1])
sp('nettle-leaved-bellflower', [7, 2, 6, 1])
sp('christmas-rose', [6, 3, 7, 1])
sp('liverleaf', [1, 6, 3, 5])
sp('sycamore-maple', [2, 6, 5, 8])
sp('european-black-elderberry', [3, 6, 5, 1])
sp('italian-maple', [8, 4, 2, 6])
sp('wood-cow-wheat', [8, 3, 1, 6])
sp('yellow-loosestrife', [7, 5, 2, 3])
sp('grass-leaved-flag', [2, 4, 1, 8])
sp('turkey-tail', [4, 1, 3, 2])
sp('rock-dimple-lichen', [8, 2, 5, 6], notes='No openly licensed photo of this lichen from within 200 km of the site; all four are from elsewhere in its range.')
sp('porcelain-mushroom', [2, 1, 7, 6])
sp('hoof-fungus', [7, 4, 5, 1], notes='No openly licensed local photo; all four are from the wider region.')
sp('blackthread-lichen', [1, 3, 2, 7])
sp('common-sunburst-lichen', [1, 4, 2, 6])

json.dump(P, open('/home/claude/packs/plitvice-lakes/work/data/picks.json', 'w'), indent=1)
print(len(P), 'species picked')
