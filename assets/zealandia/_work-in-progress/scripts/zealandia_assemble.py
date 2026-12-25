"""Build pack/ from the harvested photos, chosen cutouts, Commons site photos and research.
Writes image files, per-species info.json and work/data/assembled.json (asset list + species rows). finalize.py writes the rest."""
import sys, os, re, shutil, io
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from origin import origin
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

REF_PX = int(os.environ.get('REF_PX', 640)); REF_Q = int(os.environ.get('REF_Q', 77))
SITE_PX = int(os.environ.get('SITE_PX', 1400)); SITE_Q = int(os.environ.get('SITE_Q', 76))
CUT_PX = 640; CUT_Q = 86
R = SITE + 'research/'
H = load('harvest.json'); D = load('downloads.json'); CUTS = load('cuts.json', {}); PICKS = load('picks.json', {}); REFS = load('refs.json', {})
COM = load('commons.json', {}); SITEPICK = load('site_pick.json', {})     # title -> {folder, topic, location, note}
SUPP = load('lead_supplement.json', [])                                    # research entries written by the lead for the added species
PHOTO_NOTES = load('photo_notes.json', {})                                 # 'slug/photo_id' -> note

def has_content(e):
    if not e: return False
    blob = json.dumps(e, ensure_ascii=False)
    if 'PENDING' in blob and not e.get('facts'): return False
    return bool(e.get('facts') or e.get('behaviour') or e.get('appearance'))


# ---------- research, matched by taxon id, then slug, then scientific name
research = {}; RFILES = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']
extra_entries = []
for f in RFILES + ['_lead']:
    if f == '_lead': ents = SUPP
    else:
        p = R + f + '.json'
        if not os.path.exists(p): continue
        try: ents = json.load(open(p))
        except Exception as e: print('BAD RESEARCH FILE', f, repr(e)[:80]); continue
    for e in ents:
        if not isinstance(e, dict): continue
        e = dict(e); e['_file'] = ('lead_supplement' if f == '_lead' else f) + '.json'
        if 'NOT RESEARCHED' in (e.get('confidence_notes') or '') or not has_content(e): continue   # stubs do not block the lead's supplement
        if e.get('inat_taxon_id'): research.setdefault(('id', int(e['inat_taxon_id'])), e)
        if e.get('slug'): research.setdefault(('slug', e['slug']), e)
        if e.get('scientific_name'): research.setdefault(('sci', e['scientific_name'].split(' (')[0].strip().lower()), e)
        extra_entries.append(e)


def find_research(s):
    for k in [('id', s['taxon_id']), ('slug', s.get('species_json_slug') or s['slug']), ('slug', s['slug']), ('sci', s['sci'].lower())]:
        if k in research: return research[k]
    return None


def lic_of(c):
    if c['license'] == 'commons': return c['license_name'], c['license_url']
    return LIC[c['license']]


# Species recorded within 3 km of the valley centre but not part of the sanctuary scene (researchers' findings; see README).
COASTAL = {'long-nosed-fur-seal', 'twister', 'common-triplefin', 'deepwater-burrfish', 'olive-rockfish', 'eleven-armed-sea-star', 'new-zealand-common-cushion-star', 'short-tail-stingray', 'southern-eagle-ray'}
PESTS = {'european-rabbit', 'black-rat', 'brown-rat', 'common-hedgehog', 'common-brushtail-possum', 'domestic-cat'}
FROGS = {'southern-bell-frog', 'southern-brown-tree-frog', 'green-and-golden-bell-frog'}


def scene_of(slug):
    if slug in COASTAL: return {'in_sanctuary_scene': False, 'note': 'Coastal or harbour animal. The records come from the stretch of Wellington coast inside the 3 km search radius, not from the fenced inland valley. Do not place it in a Zealandia scene.'}
    if slug in PESTS: return {'in_sanctuary_scene': False, 'note': "Introduced pest mammal recorded in the suburbs and reserves around the sanctuary. The predator fence was built to exclude it (according to Wikipedia's Zealandia article; the sanctuary's own pages could not be fetched). Do not place it inside the fence."}
    if slug == 'house-mouse': return {'in_sanctuary_scene': True, 'note': "The one pest mammal inside the fence: mice got back in after the eradication (according to Wikipedia's Zealandia article)."}
    if slug in ('rock-pigeon', 'house-sparrow'): return {'in_sanctuary_scene': False, 'note': "Suburb bird, nearly absent from the sanctuary's forest bird counts (bird researcher's finding). Keep it out of the forest scene; it belongs at the entrance and in the streets outside."}
    if slug in FROGS: return {'in_sanctuary_scene': None, 'note': 'Introduced Australian frog. No source says it lives inside the fence; its presence there is unconfirmed.'}
    if slug == 'wellington-green-gecko': return {'in_sanctuary_scene': False, 'note': "Zealandia says wild barking geckos are extremely rare in the sanctuary (one confirmed sighting, 2010); captive-bred animals have been shown on display. Not a free-living part of the scene."}
    return {'in_sanctuary_scene': True, 'note': None}


def clear_dir(d):
    if os.path.isdir(d): shutil.rmtree(d)


for top in ('wildlife', 'vegetation', 'environment', 'features'):
    clear_dir(PACK + top)
assets = []; rows = []; used_research = set()
for s in species():
    slug, folder, common, sci, tid = s['slug'], s['folder'], s['common'], s['sci'], s['taxon_id']
    v = H[slug]; meta = {c['photo_id']: c for c in v['cands']}; files = {r['photo_id']: r for r in D.get(slug, [])}
    cat = folder.split('/')[0]; group = folder.split('/')[1]
    d = PACK + f'{folder}/{slug}'; os.makedirs(d, exist_ok=True)
    org = origin(slug, v.get('establishment'))
    e = find_research(s)
    if e: used_research.add(id(e))
    sp = {'common_name': common, 'scientific_name': sci, 'inat_taxon_id': tid}
    photo_assets = {}; plist = []
    for n, pid in enumerate(REFS.get(slug, []), 1):
        c = meta[pid]; src = WORK + files[pid]['file']
        im = Image.open(src).convert('RGB'); im.thumbnail((REF_PX, REF_PX), Image.LANCZOS)
        fn = f'{folder}/{slug}/{slug}-{n}.jpg'; im.save(PACK + fn, 'JPEG', quality=REF_Q, optimize=True, progressive=True)
        ln, lu = lic_of(c); src_name = c.get('source', 'iNaturalist')
        near = None if c['obscured'] else bool(c['near_site'])
        when = f"on {c['observed_on']} " if c.get('observed_on') else ''
        where = c.get('place') or 'a place not given'
        if c['obscured']:
            loc = f"at {where}. iNaturalist hides the exact position of this species; the public position is in the same 0.2-degree cell as the sanctuary." if c['scope'] == 'near' else f"at {where}. iNaturalist hides the exact position of this species, so it is not known whether this was at the sanctuary."
        elif near and c['km_from_site'] is None:
            loc = "at Zealandia, according to the Wikimedia Commons category it is filed in."
        elif near:
            loc = f"at {where}, about {c['km_from_site']} km from the centre of the sanctuary valley."
        else:
            loc = f"at {where}, about {round(c['km_from_site'])} km from the sanctuary. Not taken at the site."
        a = {'file': fn, 'category': cat, 'group': group, 'kind': 'photo', 'pose': None, 'faces': None, 'subject': common, 'species': sp, 'introduced': org['introduced'],
             'location': None, 'taken_near_site': near,
             'taken_at': {'place': c.get('place'), 'lat': c.get('lat'), 'lng': c.get('lng'), 'km_from_site': c.get('km_from_site'), 'date': c.get('observed_on'), 'coordinates_obscured': c['obscured']},
             'description': f"{common} ({sci}). Photographed {when}{loc}",
             'source': src_name, 'source_url': c['obs'], 'original_url': c['url_original'], 'license': ln, 'license_url': lu,
             'attribution': c['attribution'], 'author': c.get('observer_name') or c['observer'], 'author_login': c['observer'] if src_name == 'iNaturalist' else None,
             'width': im.width, 'height': im.height, 'modifications': (f'Resized from the iNaturalist large size to at most {REF_PX} px and recompressed.' if src_name == 'iNaturalist' else f'Resized from the original to at most {REF_PX} px and recompressed.'), 'derived_from': None}
        note = PHOTO_NOTES.get(f'{slug}/{pid}')
        if note: a['note'] = note
        a['in_sanctuary_scene'] = scene_of(slug)['in_sanctuary_scene']
        assets.append(a); photo_assets[pid] = a; plist.append(a)
    clist = []
    for pk in PICKS.get(slug, []):
        pid = pk['photo_id']; c = meta[pid]; cu = CUTS[f'{slug}/{pid}']
        im = Image.open(WORK + cu['png']).convert('RGBA'); im.thumbnail((CUT_PX, CUT_PX), Image.LANCZOS)
        fn = f"{folder}/{slug}/{slug}-cutout-{pk['pose']}.webp"; assert not os.path.exists(PACK + fn), fn
        im.save(PACK + fn, 'WEBP', quality=CUT_Q, method=6)
        ln, lu = lic_of(c); src = photo_assets.get(pid); src_name = c.get('source', 'iNaturalist')
        near = None if c['obscured'] else bool(c['near_site'])
        a = {'file': fn, 'category': cat, 'group': group, 'kind': 'cutout', 'pose': pk['pose'], 'faces': pk['faces'], 'subject': common, 'species': sp, 'introduced': org['introduced'],
             'location': None, 'taken_near_site': near,
             'taken_at': {'place': c.get('place'), 'lat': c.get('lat'), 'lng': c.get('lng'), 'km_from_site': c.get('km_from_site'), 'date': c.get('observed_on'), 'coordinates_obscured': c['obscured']},
             'description': f"{common}, {pk['pose'].replace('-', ' ')}, facing {pk['faces']}, with the background removed (transparent) for placing in a scene. Automatic cutout chosen by eye from a contact sheet: check the edges at full size." + (f" {pk['note']}" if pk.get('note') else ''),
             'source': src_name, 'source_url': c['obs'], 'original_url': c['url_original'], 'license': ln, 'license_url': lu,
             'attribution': c['attribution'], 'author': c.get('observer_name') or c['observer'], 'author_login': c['observer'] if src_name == 'iNaturalist' else None,
             'width': im.width, 'height': im.height, 'modifications': 'Background removed automatically (rembg, isnet-general-use), largest piece kept, cropped to the animal, resized to at most 640 px.',
             'derived_from': src['file'] if src else None}
        a['in_sanctuary_scene'] = scene_of(slug)['in_sanctuary_scene']
        assets.append(a); clist.append(a)
    # link-only list: nearest first (near-site by distance order of the vote-sorted query, then the rest)
    shipped = {pid for pid in REFS.get(slug, [])}
    rest = [c for c in v['cands'] if c['photo_id'] not in shipped]
    rest.sort(key=lambda c: (0 if c['near_site'] else 1 if (c['obscured'] and c['scope'] == 'near') else 2, c['km_from_site'] if (c['km_from_site'] is not None and not c['near_site']) else 0))
    more = [{'obs': c['obs'], 'observed_on': c.get('observed_on'), 'place': c.get('place'), 'km_from_site': c.get('km_from_site'), 'near_site': (None if c['obscured'] else c['near_site']),
             'observer': c['observer'], 'license': lic_of(c)[0], 'attribution': c['attribution'], 'url_original': c['url_original']} for c in rest[:40]]
    info = {'slug': slug, 'species_json_slug': s.get('species_json_slug'), 'common_name': common, 'scientific_name': sci, 'inat_taxon_id': tid, 'inat_url': f'https://www.inaturalist.org/taxa/{tid}',
            'group': group, 'folder': f'{folder}/{slug}', 'origin': org, 'introduced': org['introduced'], 'scene': scene_of(slug),
            'added_as_signature_species': bool(s.get('added_as_signature_species')),
            'inat_research_grade_records_within_3km': s.get('local_records'), 'openly_licensed_observations_within_3km': v.get('local_open_obs'),
            'photos': [{'file': a['file'].split('/')[-1], 'taken_near_site': a['taken_near_site'], 'taken_at': a['taken_at'], 'license': a['license'], 'attribution': a['attribution'], 'source_url': a['source_url'], 'original_url': a['original_url'], 'width': a['width'], 'height': a['height']} for a in plist],
            'cutouts': [{'file': a['file'].split('/')[-1], 'pose': a['pose'], 'faces': a['faces'], 'derived_from': (a['derived_from'] or '').split('/')[-1] or None, 'taken_near_site': a['taken_near_site'], 'license': a['license'], 'attribution': a['attribution'], 'source_url': a['source_url'], 'original_url': a['original_url'], 'width': a['width'], 'height': a['height']} for a in clist],
            'more_openly_licensed_photos': more,
            'research': ({k: val for k, val in e.items() if not k.startswith('_')} if has_content(e) else None),
            'research_file': ('references/research/' + e['_file']) if has_content(e) else None}
    json.dump(info, open(d + '/info.json', 'w'), indent=1, ensure_ascii=False)
    rows.append({'folder': folder, 'group': group, 'slug': slug, 'species_json_slug': s.get('species_json_slug'), 'common': common, 'sci': sci, 'taxon_id': tid, 'origin': org,
                 'n_photos': len(plist), 'n_near': sum(1 for a in plist if a['taken_near_site']), 'cutouts': [(a['pose'], a['faces']) for a in clist], 'has_research': has_content(e),
                 'local_records': s.get('local_records'), 'added': bool(s.get('added_as_signature_species')), 'n_more': len(more), 'scene': scene_of(slug)})


# ---------- Commons site photos
def clean_author(s):
    s = s or ''
    while True:
        t = re.sub(r'\.mw-parser-output[^{}]*\{[^{}]*\}', '', s)
        if t == s: break
        s = t
    s = re.sub(r'\s+', ' ', s).strip()
    return s[:160] or 'unknown'


def choose_licence(r):
    best = None
    for i, l in enumerate(r.get('licenses_all') or []):
        link = (r.get('license_links_all') or [None] * 9)[i] if i < len(r.get('license_links_all') or []) else None
        u = l.upper()
        if 'NC' in u or 'ND' in u: continue
        if u.startswith('CC0') or 'PUBLIC DOMAIN' in u or u.startswith('PD') or u.startswith('CC BY'):
            rank = 0 if (u.startswith('CC0') or 'PUBLIC DOMAIN' in u or u.startswith('PD')) else 1 if not u.startswith('CC BY-SA') else 2
            if best is None or rank < best[0]: best = (rank, l, link)
    return best


counters = {}
for t, pk in SITEPICK.items():
    r = COM.get(t)
    if not r or not r.get('img') or not os.path.exists(WORK + r['img']): print('site photo missing', t); continue
    lic = choose_licence(r)
    if not lic: print('NOT IN POLICY', t, r.get('licenses_all')); continue
    folder = pk['folder']; base = folder.split('/')[-1]; counters[folder] = counters.get(folder, 0) + 1
    fn = f'{folder}/{base}-{counters[folder]:02d}.jpg'; os.makedirs(PACK + folder, exist_ok=True)
    im = Image.open(WORK + r['img']).convert('RGB'); im.thumbnail((SITE_PX, SITE_PX), Image.LANCZOS)
    im.save(PACK + fn, 'JPEG', quality=SITE_Q, optimize=True, progressive=True)
    au = clean_author(r.get('author')); desc = (r.get('commons_description') or '').strip()
    desc = re.sub(r'^(English|Deutsch|Français|Español|Māori|Nederlands)\s*:\s*', '', desc)
    dual = len([l for l in (r.get('licenses_all') or [])]) > 1
    lurl = lic[2] or ('https://creativecommons.org/publicdomain/zero/1.0/' if lic[1].upper().startswith('CC0') else None)
    a = {'file': fn, 'category': folder.split('/')[0], 'group': base, 'kind': 'photo', 'pose': None, 'faces': None, 'subject': pk['topic'], 'species': None, 'introduced': None,
         'location': pk.get('location'), 'taken_near_site': None, 'taken_at': {'place': 'Zealandia, Wellington' if pk.get('at_site', True) else pk.get('place'), 'lat': (r.get('camera_coords') or {}).get('lat'), 'lng': (r.get('camera_coords') or {}).get('lng'), 'km_from_site': None, 'date': r.get('date'), 'coordinates_obscured': False},
         'description': (pk['topic'] + '. ' + (pk.get('caption') or desc[:280] or re.sub(r'\.(jpe?g|JPG|png)$', '', t))).strip(),
         'commons_title': t, 'source': 'Wikimedia Commons', 'source_url': r['source_page'], 'original_url': r['url_original'], 'license': lic[1], 'license_url': lurl,
         'attribution': (r.get('attribution_requested') or au) + ' / Wikimedia Commons / ' + lic[1], 'author': au,
         'width': im.width, 'height': im.height,
         'modifications': f"Resized from the original ({r.get('original_w')} x {r.get('original_h')} px) to at most {SITE_PX} px and recompressed.", 'derived_from': None}
    if dual: a['license_note'] = 'Offered under more than one licence on Commons (' + ', '.join(r['licenses_all']) + '); used here under ' + lic[1] + '.'
    if pk.get('note'): a['note'] = pk['note']
    assets.append(a)

save('assembled.json', {'assets': assets, 'rows': rows, 'settings': {'REF_PX': REF_PX, 'REF_Q': REF_Q, 'SITE_PX': SITE_PX, 'SITE_Q': SITE_Q}})
tot = lambda f: sum(os.path.getsize(PACK + a['file']) for a in assets if f(a)) / 1e6
print(len(assets), 'assets; species photos %.1f MB, cutouts %.1f MB, site photos %.1f MB' % (tot(lambda a: a['kind'] == 'photo' and a['species']), tot(lambda a: a['kind'] == 'cutout'), tot(lambda a: not a['species'])))
print('species', len(rows), 'with research', sum(r['has_research'] for r in rows), '| no research:', [r['slug'] for r in rows if not r['has_research']])
print('no photos:', [r['slug'] for r in rows if not r['n_photos']], '| animals without cutout:', [r['slug'] for r in rows if r['folder'].startswith('wildlife') and not r['cutouts']])
