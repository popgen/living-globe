# Builds assets/places/machu-picchu/place.js from the asset pack, the hand-made cast table below and stations.json.
import json, glob, os, re
from PIL import Image
REPO = '/home/claude/globe'; PACK = REPO + '/assets/machu-picchu'; OUT = REPO + '/assets/places/machu-picchu'
man = {a['file']: a for a in json.load(open(PACK + '/manifest.json'))['assets']}
info = {}
for f in glob.glob(PACK + '/wildlife/*/*/info.json'):
    d = json.load(open(f)); info[d['slug']] = d

# slug: (longest dimension in metres as the cutout shows it, behaviour, how many, options, which way the pack cutout faces, pose, local name)
CAST = {
 'mountain-viscacha':       (0.36, 'stand', 2, {'rate': .22, 'group': 2, 'move': {'every': 9, 'air': .45, 'reach': .5, 'lift': .14}}, 'right', 'sitting', 'vizcacha'),
 'rufous-collared-sparrow': (0.14, 'stand', 3, {'rate': .5, 'group': 3, 'move': {'every': 1.7, 'air': .28, 'reach': .4, 'lift': .05, 'peck': 22}}, 'left', 'standing', 'gorrión de collar rufo'),
 'ochoa-whorltail-iguana':  (0.20, 'stand', 1, {'rate': .05}, 'right', 'basking', None),
 'oxyrhopus-erdisii':       (0.45, 'stand', 1, {'rate': .02, 'move': {'glide': .5}}, 'front', 'moving', None),
 'llama':                   (1.85, 'stand', 0, {}, 'right', 'standing', 'llama'),
 'inca-wren':               (0.15, 'stand', 0, {}, 'left', 'perched', 'cucarachero inca'),
 'blue-and-white-swallow':  (0.20, 'fly', 3, {'d': [7, 16], 'rate': [26, 44], 'p': [3, 18], 'gap': [2, 9], 'swoop': 5}, 'left', 'perched', 'golondrina azul y blanco'),
 'white-bellied-hummingbird': (0.10, 'stand', 0, {}, 'right', 'perched', 'colibrí de vientre blanco'),
 'american-kestrel':        (0.55, 'fly', 1, {}, 'right', 'flying', 'cernícalo americano'),
 'andean-condor':           (2.9, 'soar', 1, {'far': True, 'pitch': 26, 'chance': .2}, 'front', 'flying', 'kuntur'),
 'actinote-negra':          (0.05, 'flutter', 2, {}, 'front', 'wings open', None),
 'sunburst-satyr':          (0.045, 'flutter', 1, {}, 'front', 'wings open', None),
 'madyes-swallowtail':      (0.08, 'flutter', 1, {}, 'front', 'wings open', None),
}
NOTES = {
 'mountain-viscacha': 'Looks like a rabbit with a long, bushy tail. It spends much of the day sunning and grooming on walls and boulders, and gives a sharp whistle when alarmed. This is the mammal most often recorded in the ruins.',
 'rufous-collared-sparrow': 'Grey head striped with black and a rufous collar. It feeds on the ground on seeds and insects and is tame around people. It is the most recorded bird near the citadel.',
 'ochoa-whorltail-iguana': 'A small lizard of sunlit steps, rocks and low walls, active through the middle of the day. Males have a lime-green wash along the flanks.',
 'oxyrhopus-erdisii': "Erdis's false coral snake was first described from Machu Picchu and is known only from the Cusco region. Almost nothing has been published about how it lives.",
 'llama': 'Llamas here are domestic animals kept on the citadel, not wildlife. They graze the terraces and the plaza lawn in a loose herd.',
 'inca-wren': 'The signature bird of the ruins: russet back, white eyebrow and a boldly streaked breast. Pairs forage low in bamboo and scrub beside the paths.',
 'blue-and-white-swallow': 'Glossy dark blue above and white below. It catches insects in the air over the plazas and terraces in fluttery arcs.',
 'white-bellied-hummingbird': 'Light green above and white below, with a nearly straight bill. It feeds at flowering shrubs in open, sunny edges.',
 'american-kestrel': 'A small falcon. It hunts from a high perch, or hovers in place on fast wingbeats with its tail fanned before dropping on prey.',
 'andean-condor': "Rare here. It is on the sanctuary's species list, but birding tours that spent days at Machu Picchu reported condors only at other sites. It soars on flat wings with fingered tips and almost never flaps.",
 'actinote-negra': 'An orange and black butterfly with a slow, conspicuous flight, read as a warning that it tastes bad.',
 'sunburst-satyr': 'A dark butterfly of the cloud forest. Butterflies of its genus mostly sit on rocks with their wings closed and fly a short way when the sun comes out.',
 'madyes-swallowtail': 'A dark swallowtail with a row of yellowish marks near the wing edges. Its caterpillars feed on pipevines.',
}
def taken(a):
    t = a.get('taken_at') or {}
    if t.get('km_from_citadel') is None: return None
    km = t['km_from_citadel']
    place = t.get('place') or ''
    return ('%.1f km from the citadel' % km) if km <= 12 else 'elsewhere in Peru' if (km < 1200 and ('Per' in place or 'PE' in place)) else 'outside Peru' if km > 1500 else 'outside Machu Picchu'
def entry(slug, cid, path, w, h, faces, pose, a, common=None):
    d = info[slug]; pid = re.search(r'/photos/(\d+)/original\.(\w+)', a.get('original_url') or '')
    e = {'id': cid, 'slug': slug, 'file': path, 'w': w, 'h': h, 'common': common or d['common_name'].split(' (')[0], 'sci': d['scientific_name'], 'taxon_id': d['inat_taxon_id'],
         'faces': faces, 'pose': pose, 'license': a.get('license'), 'attribution': a.get('attribution'), 'obs': (a.get('source_url') or '').replace('http://', 'https://')}
    if pid: e['photo_id'] = int(pid.group(1)); e['ext'] = pid.group(2)
    if CAST[slug][6]: e['local'] = CAST[slug][6]
    if taken(a): e['taken'] = taken(a)
    return e
cut = []
for slug, c in CAST.items():
    d = info[slug]; rel = d['folder'] + '/' + d['cutout']; a = man[rel]
    cut.append(entry(slug, slug, 'machu-picchu/' + rel, a['width'], a['height'], c[4], c[5], a))
# Higher-resolution cutouts made for the walk itself (assets/places/machu-picchu/cutouts/), listed in extra.json
extra = json.load(open('extra.json')) if os.path.exists('extra.json') else []
for x in extra:
    src = man.get(x.get('from_pack', ''), {}); a = dict(src); a.update(x.get('meta', {}))
    im = Image.open(OUT + '/cutouts/' + x['file'])
    e = entry(x['slug'], x['id'], 'places/machu-picchu/cutouts/' + x['file'], im.width, im.height, x['faces'], x['pose'], a)
    if x.get('len'): e['len'] = x['len']
    if x.get('replace'): cut = [c for c in cut if c['id'] != x['replace']]
    cut.append(e)
stations = json.load(open('stations.json')) if os.path.exists('stations.json') else []
# Short names for the viewpoint line; the longer description stays as `about`
SHORT = {'plaza-lawn-west-wall': 'Main plaza lawn', 'quarry-boulders': 'Quarry boulders', 'niche-house-valley-rim': 'House with niches on the valley rim', 'intihuatana': 'Intihuatana',
         'north-lawn-standing-rock': 'North lawn', 'lower-town-window': 'Lower-town window', 'southeast-lawn-overlook': 'South-east lawn', 'upper-terraces-classic-view': 'Upper terraces, the classic view',
         'east-terraces-water-channel': 'Eastern terraces', 'upper-town-plaza-view': 'Upper town, looking over the plaza', 'east-houses-stairway': 'Stairway among the eastern houses'}
for st in stations:
    if st['id'] in SHORT and st['name'] != SHORT[st['id']]: st['about'] = st['name']; st['name'] = SHORT[st['id']]
    if st['id'] == 'plaza-overlook':   # the opening view: keep the hunched sitting viscacha that was checked there
        for c in st['cast']:
            if c['kind'] == 'mountain-viscacha': c['cut'] = 'mountain-viscacha'
def js(o, ind=0): return json.dumps(o, ensure_ascii=False)
kinds = ',\n'.join("    '%s': [%s, '%s', %d%s]" % (s, c[0], c[1], c[2], (', ' + js(c[3])) if c[3] else '') for s, c in CAST.items())
notes = ',\n'.join("    '%s': %s" % (s, js(NOTES[s])) for s in CAST)
cuts = ',\n'.join('    ' + js(c) for c in cut)
sts = ',\n'.join('    ' + js(s) for s in stations)
out = f'''// Machu Picchu citadel, Cusco, Peru. Steep stone terraces at about 2,430 m, walked through Google's linked 360° photos.
// Built from the research and asset pack in assets/machu-picchu/ (see its README, manifest.json and CREDITS.md).
// Who is here: only kinds with accurately located iNaturalist records inside the citadel (within 450 m of the main plaza),
// plus the llamas kept on site. Forest and river species in the pack are left out of this walk on purpose.
LivingPlaces.define('machu-picchu', {{
  name: 'Machu Picchu', sub: 'the Inca citadel above the Urubamba, Cusco, Peru', lat: -13.16333, lng: -72.54556,
  terrain: 'steep',         // sighting coordinates cannot say which terrace an animal was on, so ground animals go on the path or at viewpoints
  radiusKm: 0.45, miniZoom: 16.6, miniMaxZoom: 17,   // sharper satellite tiles do not exist here
  pathAt: 'viewpoints',     // stairs and drops are everywhere, so animals stand on the path only at viewpoints marked as level ground
  start: {{pano: 'ZJFJVfpqqVgC7yLdCiN32g', lat: -13.163314, lng: -72.545551, heading: 114, pitch: 0}},   // on the rocks above the main plaza
  base: 'assets/',
  caption: 'Animals recorded inside the citadel, cut out from real photos. Butterflies, swallows and a kestrel pass by anywhere; at the viewpoints the rest were placed by hand on the walls, rocks and grass. Tap one.',
  // slug: [longest dimension in metres, behaviour, how many, options]
  //   count 0 = only where a viewpoint places it. Birds that fly past use only their in-flight cutouts; perched ones are for viewpoints.
  //   d, rate, p, gap, swoop = metres away, degrees a second, pitch range, seconds between passes and rise and fall of a fly-past.
  //   rate = share of panoramas where it turns up on the path, group = most at once,
  //   move = hops between resting spots (seconds between hops, seconds in the air, metres of reach, metres of lift, peck angle).
  kinds: {{
{kinds}
  }},
  notes: {{
{notes}
  }},
  cutouts: [
{cuts}
  ],
  // Viewpoints set up by looking at each panorama: cast entries are [heading, pitch, metres away] of where the animal's feet are.
  stations: [
{sts}
  ]
}});
'''
LIC = {'cc0': 'CC0 1.0 (no rights reserved)', 'cc-by': 'CC BY 4.0', 'cc-by-sa': 'CC BY-SA 4.0'}
rows = ['# Credits for the Machu Picchu walk', '', 'Every animal in the walk is cut out from one photograph. The cutouts are edited versions of these photos (background removed, resized).',
        'CC BY and CC BY-SA photos require the credit below; CC BY-SA cutouts are shared under the same licence.', '', '| Cutout | Animal | Licence | Credit | Source |', '| --- | --- | --- | --- | --- |']
for c in cut: rows.append('| `%s` | %s (*%s*) | %s | %s | %s |' % (c['file'].split('/')[-1], c['common'], c['sci'], LIC.get((c.get('license') or '').lower(), c.get('license')), c['attribution'], c['obs']))
open(OUT + '/CREDITS.md', 'w').write('\n'.join(rows) + '\n')
open(OUT + '/place.js', 'w').write(out); print('wrote', len(out), 'bytes;', len(cut), 'cutouts;', len(stations), 'stations')
