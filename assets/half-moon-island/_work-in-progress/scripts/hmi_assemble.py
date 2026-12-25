"""Assemble the pack: per-species info.json, cutout files, site photos, manifest.json, manifest.csv, CREDITS.md.
Reads work/data/{cands,refs,final_cuts,cuts,commons_dl,commons_meta}.json, scripts/picks.py, scripts/site_plan.py and research/*.json."""
import sys, json, os, re, csv, shutil, collections
sys.path.insert(0, '/home/claude/packs/half-moon-island/work/scripts')
from picks import REF, FINAL
import site_plan
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W = '/home/claude/packs/half-moon-island/'; D = W + 'work/data/'; PACK = W + 'pack/'; R = W + 'research/'
cfg = json.load(open(W + 'config.json'))
S = json.load(open(W + 'species.json')); EXTRA = json.load(open(D + 'species_extra.json'))
C = json.load(open(D + 'cands.json')); REFS = json.load(open(D + 'refs.json')); FC = json.load(open(D + 'final_cuts.json'))
LIC = {'cc0': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'), 'cc-by': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'), 'cc-by-sa': ('CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/')}
NEAR, REG = cfg['near_km'], cfg['region_km']
PHOTO_NOTES = getattr(site_plan, 'PHOTO_NOTES', {}); CUT_NOTES = getattr(site_plan, 'CUT_NOTES', {})

# ---------- research, matched by taxon id, then slug, then scientific name
RFILES = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']
by_tid, by_slug, by_sci = {}, {}, {}; research_missing = []
for f in RFILES:
    p = R + f + '.json'
    if not os.path.exists(p): research_missing.append(f + '.json'); continue
    for e in json.load(open(p)):
        e['_file'] = f + '.json'
        if e.get('inat_taxon_id'): by_tid.setdefault(e['inat_taxon_id'], e)
        if e.get('slug'): by_slug.setdefault(e['slug'], e)
        if e.get('scientific_name'): by_sci.setdefault(e['scientific_name'].split(' (')[0].strip().lower(), e)
SUP = {}
if os.path.exists(D + 'animals_invertebrates_supplement.json'):
    for e in json.load(open(D + 'animals_invertebrates_supplement.json')):
        e['_file'] = 'animals_invertebrates_supplement.json'; SUP[e['slug']] = e
def find_research(sp):
    e = by_tid.get(sp['taxon_id']) or by_slug.get(sp['slug']) or by_sci.get(sp['sci'].lower())
    # the invertebrate researcher delivered placeholders only: use the lead's sourced supplement for those species
    if (e is None or 'PLACEHOLDER' in (e.get('status_at_site') or '')) and sp['slug'] in SUP: return SUP[sp['slug']]
    return e

def scope_words(c):
    if c['scope'] == 'near': return f"Taken at or near Half Moon Island (within {NEAR} km)."
    if c['scope'] == 'region': return f"Not taken at Half Moon Island: no openly licensed local photo was suitable, so this one is from elsewhere in the South Shetland Islands and Antarctic Peninsula region (within {REG} km)."
    return "Not taken in the region: from elsewhere in the species' range."
def taken_at(c): return {'place': c.get('place'), 'lat': c.get('lat'), 'lng': c.get('lng'), 'km_from_site': c.get('km_from_site'), 'date': c.get('observed_on')}
def where(c):
    s = f"Photographed {('on ' + c['observed_on'] + ' ') if c.get('observed_on') else ''}at {c.get('place') or 'a place not given'}"
    if c.get('km_from_site') is not None: s += f", about {c['km_from_site']:.0f} km from Half Moon Island" if c['km_from_site'] >= 1 else ", on Half Moon Island"
    return s + '.'
def author(c): return c.get('observer_name') or c['observer']

assets = []; rows = []
for sp in S + EXTRA:
    slug, folder, tid = sp['slug'], sp['folder'], sp['taxon_id']; cat, group = folder.split('/')
    d = PACK + f'{folder}/{slug}'; os.makedirs(d, exist_ok=True)
    cs = C.get(slug, {'cands': [], 'totals': {}}); cands = cs['cands']; e = find_research(sp)
    species = {'common_name': sp['common'], 'scientific_name': sp['sci'], 'inat_taxon_id': tid}
    photos = []; used = set()
    for r in REFS.get(slug, []):
        c = cands[r['idx']]; used.add(c['photo_id']); ln, lu = LIC[c['license']]
        a = {'file': r['file'], 'category': cat, 'group': group, 'kind': 'photo', 'subject': sp['common'], 'species': species, 'location': None,
             'taken_near_site': c['scope'] == 'near', 'taken_scope': c['scope'], 'taken_at': taken_at(c),
             'description': f"{sp['common']} ({sp['sci']}). {where(c)} {scope_words(c)}",
             'source': 'iNaturalist', 'source_url': c['obs'], 'original_url': c['url_original'], 'license': ln, 'license_url': lu, 'attribution': c['attribution'], 'author': author(c),
             'width': r['w'], 'height': r['h'], 'modifications': 'Resized from the iNaturalist 1024 px version to at most 800 px and recompressed.', 'derived_from': None}
        if r['file'] in PHOTO_NOTES: a['note'] = PHOTO_NOTES[r['file']]
        assets.append(a); photos.append(a)
    cutouts = []
    for p in FINAL.get(slug, []):
        i, pose, faces = p[0], p[1], p[2]; f = FC.get(f'{slug}/{pose}')
        if not f or f.get('fail'): print('MISSING final cut', slug, pose); continue
        c = cands[i]; used.add(c['photo_id']); ln, lu = LIC[c['license']]
        im = Image.open(f'{W}work/final/{slug}-cutout-{pose}.png'); fn = f'{folder}/{slug}/{slug}-cutout-{pose}.webp'; im.save(PACK + fn, quality=86, method=6)
        src = [a for a in photos if a['source_url'] == c['obs'] and a['original_url'] == c['url_original']]
        a = {'file': fn, 'category': cat, 'group': group, 'kind': 'cutout', 'pose': pose, 'faces': faces, 'subject': sp['common'], 'species': species, 'location': None,
             'taken_near_site': c['scope'] == 'near', 'taken_scope': c['scope'], 'taken_at': taken_at(c),
             'description': f"{sp['common']}, {pose.replace('-', ' ')}, facing {faces}, background removed (transparent) for placing in a scene. Cut from a photo: {where(c).lower()[0].upper() + where(c)[1:]} {scope_words(c)} Automatic cutout chosen by eye: check the edges at full size before use.",
             'source': 'iNaturalist', 'source_url': c['obs'], 'original_url': c['url_original'], 'license': ln, 'license_url': lu, 'attribution': c['attribution'], 'author': author(c),
             'width': im.width, 'height': im.height, 'modifications': 'Background removed automatically (rembg, isnet-general-use), cropped to the animal, resized to at most 640 px.',
             'derived_from': src[0]['file'] if src else c['url_original']}
        if f'{slug}/{pose}' in CUT_NOTES: a['note'] = CUT_NOTES[f'{slug}/{pose}']
        assets.append(a); cutouts.append(a)
    # cutouts made from Wikimedia Commons photos taken on the island are added by the site step (site_plan.COMMONS_CUTS)
    # ---- further openly licensed photos, by link only, nearest first
    rest = [c for c in cands if c['photo_id'] not in used and not (slug, cands.index(c)) in getattr(site_plan, 'BAD_PHOTOS', set())]
    rest.sort(key=lambda c: (c['photo_index_in_obs'] > 0, c['km_from_site'] if c.get('km_from_site') is not None else 1e9))
    more = [{'scope': c['scope'], 'km_from_site': c.get('km_from_site'), 'place': c.get('place'), 'observed_on': c.get('observed_on'), 'obs': c['obs'], 'observer': c['observer'],
             'license': c['license'], 'attribution': c['attribution'], 'photo_id': c['photo_id'], 'url_original': c['url_original']} for c in rest[:40]]
    rows.append({'sp': sp, 'photos': photos, 'cutouts': cutouts, 'more': more, 'research': e, 'totals': cs.get('totals', {})})

# ---------- site photos and Commons-derived cutouts
site_assets, commons_cut_assets = site_plan.build(PACK, W)
for a in commons_cut_assets:
    for r in rows:
        if r['sp']['slug'] == a.pop('_slug'):
            a['species'] = {'common_name': r['sp']['common'], 'scientific_name': r['sp']['sci'], 'inat_taxon_id': r['sp']['taxon_id']}; a['subject'] = r['sp']['common']
            r['cutouts'].append(a); break
assets_all = []
for r in rows: assets_all += r['photos'] + r['cutouts']
assets_all += site_assets

# ---------- info.json per species
for r in rows:
    sp = r['sp']; e = r['research']
    def slim(a, keys): return {k: a.get(k) for k in keys if a.get(k) is not None or k in ('taken_near_site',)}
    info = {'slug': sp['slug'], 'common_name': sp['common'], 'scientific_name': sp['sci'], 'inat_taxon_id': sp['taxon_id'], 'inat_url': f"https://www.inaturalist.org/taxa/{sp['taxon_id']}",
            'group': sp['group'], 'folder': f"{sp['folder']}/{sp['slug']}",
            'research_grade_records_near_site': sp.get('local_records'),
            'openly_licensed_observations': {'near_site_within_%d_km' % NEAR: r['totals'].get('near'), 'region_within_%d_km' % REG: r['totals'].get('region'), 'anywhere': r['totals'].get('world')},
            'photos': [dict(file=a['file'].split('/')[-1], **slim(a, ['taken_near_site', 'taken_scope', 'taken_at', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'author', 'width', 'height', 'note'])) for a in r['photos']],
            'cutouts': [dict(file=a['file'].split('/')[-1], **slim(a, ['pose', 'faces', 'derived_from', 'taken_near_site', 'taken_scope', 'taken_at', 'source', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'author', 'width', 'height', 'note'])) for a in r['cutouts']],
            'more_openly_licensed_photos': r['more'],
            'research': {k: v for k, v in e.items() if not k.startswith('_')} if e else None, 'research_file': ('references/research/' + e['_file']) if e else None}
    if sp.get('added'): info['note'] = 'Not in the original species list (which came from iNaturalist record counts): added because the vegetation research names it as a main component of the island\'s plant cover.'
    json.dump(info, open(PACK + f"{sp['folder']}/{sp['slug']}/info.json", 'w'), indent=1, ensure_ascii=False)

json.dump({'assets': assets_all, 'rows': [{'slug': r['sp']['slug'], 'folder': r['sp']['folder'], 'group': r['sp']['group'], 'common': r['sp']['common'], 'sci': r['sp']['sci'], 'tid': r['sp']['taxon_id'], 'added': bool(r['sp'].get('added')), 'local_records': r['sp'].get('local_records'),
            'n_photos': len(r['photos']), 'n_near': sum(1 for a in r['photos'] if a['taken_near_site']), 'n_region': sum(1 for a in r['photos'] if a.get('taken_scope') == 'region'), 'n_world': sum(1 for a in r['photos'] if a.get('taken_scope') == 'world'),
            'cutouts': [(a['pose'], a['faces']) for a in r['cutouts']], 'n_more': len(r['more']), 'has_research': bool(r['research']), 'research_file': r['research']['_file'] if r['research'] else None} for r in rows],
           'research_missing': research_missing}, open(D + 'assembled.json', 'w'), indent=1, ensure_ascii=False)
tot = sum(os.path.getsize(PACK + a['file']) for a in assets_all)
print(len(assets_all), 'image assets', round(tot / 1e6, 1), 'MB;', collections.Counter(a['kind'] for a in assets_all), collections.Counter(a['category'] for a in assets_all))
print('no research:', [r['sp']['slug'] for r in rows if not r['research']])
print('no photos:', [r['sp']['slug'] for r in rows if not r['photos']])
print('animals without cutout:', [r['sp']['slug'] for r in rows if r['sp']['folder'].startswith('wildlife') and not r['cutouts']])
