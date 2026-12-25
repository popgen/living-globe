"""Step 5a: build pack/ from the work folder: species photos, cutouts, info.json, site photos, manifest.json, manifest.csv, CREDITS.md."""
import sys, json, os, re, csv, shutil, collections
from PIL import Image
SITE = '/home/claude/packs/sungei-buloh/'; W = SITE + 'work/'; PACK = SITE + 'pack/'; R = SITE + 'research/'
cfg = json.load(open(SITE + 'config.json')); S = json.load(open(SITE + 'species.json'))
harv = json.load(open(W + 'data/harvest.json')); picks = json.load(open(W + 'data/picks.json')); choices = json.load(open(W + 'data/choices.json'))
final = json.load(open(W + 'data/final.json')) if os.path.exists(W + 'data/final.json') else {}
com = json.load(open(W + 'data/commons.json')); cch = json.load(open(W + 'data/commons_choice.json')) if os.path.exists(W + 'data/commons_choice.json') else {}
PHOTO_PX = int(os.environ.get('PHOTO_PX', 800)); PHOTO_Q = int(os.environ.get('PHOTO_Q', 78)); SITE_PX = int(os.environ.get('SITE_PX', 1400)); SITE_Q = int(os.environ.get('SITE_Q', 78))
LIC = {'cc0': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'), 'cc-by': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'), 'cc-by-sa': ('CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/')}
NEAR = cfg['near_km']
# ---- research lookup: taxon id, then slug, then scientific name
def is_stub(e):
    """A research entry that is only a placeholder: marked PLACEHOLDER or PENDING, or with no name or no content."""
    if not isinstance(e, dict): return True
    if any(k in e for k in ('PLACEHOLDER', 'PENDING')): return True
    if any(isinstance(v, str) and v.strip().upper() in ('PENDING', 'PLACEHOLDER', 'TODO') for v in e.values()): return True
    if not e.get('scientific_name'): return True
    return not (e.get('facts') or e.get('behaviour') or e.get('appearance'))
research = {}
for f in ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']:
    p = R + f + '.json'
    if not os.path.exists(p): continue
    for e in json.load(open(p)):
        if is_stub(e): continue
        e = dict(e); e['_file'] = f + '.json'
        if e.get('inat_taxon_id'): research.setdefault(('tid', e['inat_taxon_id']), e)
        research.setdefault(('slug', e.get('slug')), e); research.setdefault(('sci', e['scientific_name'].split(' (')[0].strip().lower()), e)
def find_research(sp):
    for k in [('tid', sp['taxon_id']), ('slug', sp['slug']), ('sci', sp['sci'].lower())]:
        if k in research: return research[k]
    return None
# ---- start clean
for d in ['wildlife', 'vegetation', 'environment', 'features']:
    if os.path.isdir(PACK + d): shutil.rmtree(PACK + d)
assets = []; species_rows = []
KIND = {'violet-vinegar-crab': 'crab', 'singapore-vinegar-crab': 'crab', 'face-banded-mangrove-crab': 'crab', 'pink-and-white-fingered-vinegar-crab': 'crab', 'lined-nerite': 'marine snail', 'mangrove-horseshoe-crab': 'horseshoe crab',
        'african-giant-snail': 'land snail (filed under marine-and-other only because the species list has no land-mollusc group)', 'giant-blonde-snail': 'land snail (filed under marine-and-other only because the species list has no land-mollusc group)'}
def kind_label(slug, grp, e):
    if slug in KIND: return KIND[slug]
    if grp == 'invertebrates': return {'arachnid': 'spider', 'insect': 'insect'}.get((e or {}).get('group'), 'insect or spider')
    return {'birds': 'bird', 'mammals': 'mammal', 'reptiles-amphibians': 'reptile', 'fish': 'fish', 'plants': 'plant', 'fungi-and-lichens': 'fungus'}.get(grp, grp)
def save_jpg(src, dst, maxpx, q):
    im = Image.open(src).convert('RGB'); ow, oh = im.size
    if max(im.size) > maxpx: im.thumbnail((maxpx, maxpx), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True); im.save(dst, quality=q, optimize=True, progressive=True); return im.size, (ow, oh)
def credit(p):
    a = p.get('attribution') or ''
    if p['license'] == 'cc0' or 'no rights reserved' in a:
        nm = p.get('observer_name') or p['observer']
        return f"{nm} (iNaturalist user {p['observer']}), no rights reserved (CC0)"
    return a
def taken(p):
    return {'place': p.get('place'), 'lat': p.get('lat'), 'lng': p.get('lng'), 'km_from_site': p.get('km_from_site'), 'date': p.get('observed_on'), 'coordinates_obscured': bool(p.get('obscured')), 'search_scope': p['scope']}
def where_text(p):
    w = p.get('place') or 'location not given'
    if p.get('near_site'): return f"at {w}, about {p['km_from_site']} km from the reserve centre"
    if p.get('obscured'): return f"at {w} (exact location hidden by iNaturalist, so it cannot be confirmed as taken at the reserve)"
    if p.get('km_from_site') is not None: return f"at {w}, about {round(p['km_from_site'])} km from the reserve; not taken at the reserve"
    return f"at {w}; not taken at the reserve"
for sp in S:
    slug, folder, common, sci, tid = sp['slug'], sp['folder'], sp['common'], sp['sci'], sp['taxon_id']
    cat, grp = folder.split('/'); animal = cat == 'wildlife'
    v = harv.get(slug, {'cands': [], 'totals_open_licence': {}}); ps = picks.get(slug, []); ch = choices.get(slug, {'cutouts': [], 'refs': []})
    fin = [r for r in final.get(slug, []) if r.get('file') and os.path.exists(r['file'])] if animal else []
    fin2 = []
    for c in ch['cutouts']:
        m = [r for r in fin if r['pose'] == c['pose'] and r['idx'] == c['idx'] and (r.get('erase') or '') == (c.get('erase') or '')]
        if m: fin2.append(dict(m[-1], faces=c['faces'], note=c.get('note')))
    fin = fin2
    order = []
    for i in [r['idx'] for r in fin] + ch['refs']:
        if i not in order and 1 <= i <= len(ps): order.append(i)
    order = order[:4]
    d = PACK + f'{folder}/{slug}/'; os.makedirs(d, exist_ok=True)
    e = find_research(sp); spec = {'common_name': common, 'scientific_name': sci, 'inat_taxon_id': tid}
    files = {}; photo_entries = []
    for n, i in enumerate(order, 1):
        p = ps[i - 1]; fn = f'{folder}/{slug}/{slug}-{n}.jpg'
        (w, h), _ = save_jpg(p['local'], PACK + fn, PHOTO_PX, PHOTO_Q); ln, lu = LIC[p['license']]
        a = {'file': fn, 'category': cat, 'group': grp, 'kind': 'photo', 'subject': common, 'species': spec, 'location': None,
             'taken_near_site': bool(p.get('near_site')), 'taken_at': taken(p),
             'description': f"{common} ({sci}). Photographed {('on ' + p['observed_on'] + ' ') if p.get('observed_on') else ''}{where_text(p)}.",
             'source': 'iNaturalist', 'source_url': p['obs'], 'original_url': p['url_original'], 'license': ln, 'license_url': lu, 'attribution': credit(p), 'author': p['observer'],
             'width': w, 'height': h, 'modifications': f'Resized from the iNaturalist large size (1024 px) to at most {PHOTO_PX} px and recompressed.'}
        assets.append(a); files[i] = a; photo_entries.append(a)
    cut_entries = []
    for r in fin:
        src = files.get(r['idx']); p = ps[r['idx'] - 1]; fn = f'{folder}/{slug}/{slug}-cutout-{r["pose"]}.webp'
        shutil.copy(r['file'], PACK + fn); im = Image.open(PACK + fn); ln, lu = LIC[p['license']]
        note = r.get('note')
        a = {'file': fn, 'category': cat, 'group': grp, 'kind': 'cutout', 'pose': r['pose'], 'faces': r['faces'], 'subject': common, 'species': spec, 'location': None,
             'taken_near_site': bool(p.get('near_site')), 'taken_at': taken(p),
             'description': f"{common}, pose '{r['pose']}', facing {r['faces']}, background removed (transparent) for placing in a scene." + (f' {note}' if note else '') + ' Automatic cutout chosen and checked by eye at reduced size: inspect the edges before use.',
             'source': 'iNaturalist', 'source_url': p['obs'], 'original_url': p['url_original'], 'license': ln, 'license_url': lu, 'attribution': credit(p), 'author': p['observer'],
             'width': im.width, 'height': im.height, 'modifications': 'Background removed automatically (rembg, isnet-general-use), ' + ('re-cut from a crop of the full-resolution original' if 'recut' in (r.get('method') or '') else 'cut from the 1024 px photo') + ', cropped to the animal and resized to at most 640 px.',
             'derived_from': src['file'] if src else None}
        if note: a['note'] = note
        assets.append(a); cut_entries.append(a)
    used = {ps[i - 1]['photo_id'] for i in order}
    rank = {'near': 0, 'region': 1, 'world': 2}
    rest = [c for c in v['cands'] if c['photo_id'] not in used]
    def key(c):
        sc = 0 if c.get('near_site') else max(1, rank[c['scope']]) if not c.get('near_site') and c['scope'] != 'near' else 1
        kmb = 0 if sc == 0 else (round((c['km_from_site'] if c.get('km_from_site') is not None else 99999) / 5.0))
        return (c['photo_rank'] > 0, sc, kmb)
    rest = sorted(rest, key=key)[:40]
    more = [{'scope': 'near' if c.get('near_site') else ('region' if c['scope'] == 'near' else c['scope']), 'obs': c['obs'], 'observed_on': c.get('observed_on'), 'place': c.get('place'), 'km_from_site': c.get('km_from_site'), 'coordinates_obscured': bool(c.get('obscured')),
             'observer': c['observer'], 'license': LIC[c['license']][0], 'attribution': credit(c), 'photo_id': c['photo_id'], 'url_original': c['url_square'].replace('/square.', '/original.')} for c in rest]
    info = {'slug': slug, 'common_name': common, 'scientific_name': sci, 'inat_taxon_id': tid, 'inat_url': f'https://www.inaturalist.org/taxa/{tid}', 'group': grp, 'kind_of_organism': kind_label(slug, grp, e), 'folder': f'{folder}/{slug}',
            'research_grade_records_within_3_km': sp.get('local_records'), 'openly_licensed_observations': {'within_3_km': v['totals_open_licence'].get('near'), 'within_40_km': v['totals_open_licence'].get('region'), 'anywhere': v['totals_open_licence'].get('world')},
            'photos': [{'file': a['file'].split('/')[-1], 'taken_near_site': a['taken_near_site'], 'taken_at': a['taken_at'], 'license': a['license'], 'attribution': a['attribution'], 'source_url': a['source_url'], 'original_url': a['original_url'], 'width': a['width'], 'height': a['height']} for a in photo_entries],
            'cutouts': [{'file': a['file'].split('/')[-1], 'pose': a['pose'], 'faces': a['faces'], 'derived_from': (a['derived_from'] or '').split('/')[-1] or None, 'source_url': a['source_url'], 'license': a['license'], 'attribution': a['attribution'], 'width': a['width'], 'height': a['height'], 'note': a.get('note')} for a in cut_entries],
            'more_openly_licensed_photos': more,
            'research': {k: val for k, val in e.items() if not k.startswith('_')} if e else None, 'research_file': ('references/research/' + e['_file']) if e else None}
    json.dump(info, open(d + 'info.json', 'w'), indent=1, ensure_ascii=False)
    species_rows.append({'folder': folder, 'slug': slug, 'common': common, 'sci': sci, 'tid': tid, 'photos': len(photo_entries), 'near_photos': sum(1 for a in photo_entries if a['taken_near_site']), 'cutouts': [(a['pose'], a['faces']) for a in cut_entries], 'has_research': bool(e), 'more': len(more), 'local_records': sp.get('local_records'), 'kind': kind_label(slug, grp, e).split(' (')[0]})
# ---- Commons site photos
def clean_author(s):
    s = s or ''
    while True:
        t = re.sub(r'\.mw-parser-output[^{}]*\{[^{}]*\}', '', s)
        if t == s: break
        s = t
    s = re.sub(r'\s+', ' ', s).strip(); s = re.sub(r'\s*\(?talk\)?\s*$', '', s)
    return s[:140] or 'unknown'
def lic_url(short, link):
    if link and link.startswith('http'): return link
    m = re.match(r'CC (BY(?:-SA)?) (\d\.\d)(?: (\w+))?', short or '')
    if m: return f"https://creativecommons.org/licenses/{m.group(1).lower()}/{m.group(2)}/" + (f"{m.group(3).lower()}/" if m.group(3) else '')
    if (short or '').startswith('CC0'): return 'https://creativecommons.org/publicdomain/zero/1.0/'
    return 'https://creativecommons.org/publicdomain/mark/1.0/'
counter = collections.Counter()
for t, c in cch.items():
    r = com.get(t)
    if not r or not r.get('local') or not r.get('license_in_policy'): print('SKIP site photo', t); continue
    cat, fol = c['cat'], c['folder']; counter[(cat, fol)] += 1; fn = f"{cat}/{fol}/{fol}-{counter[(cat, fol)]:02d}.jpg"
    (w, h), (dw, dh) = save_jpg(r['local'], PACK + fn, SITE_PX, SITE_Q)
    au = clean_author(r.get('author')); lic = r['license'].strip()
    desc = re.sub(r'^(English|Deutsch|Français|中文|Bahasa Melayu)\s*:\s*', '', (r.get('commons_description') or '').strip())
    a = {'file': fn, 'category': cat, 'group': fol, 'kind': 'photo', 'subject': c['subject'], 'species': None, 'location': c.get('location'),
         'taken_near_site': c.get('at_site', True), 'taken_at': {'place': c.get('place', 'Sungei Buloh Wetland Reserve, Singapore'), 'lat': (r.get('coords') or [None, None])[0], 'lng': (r.get('coords') or [None, None])[1], 'date': r.get('date')},
         'description': (c['seen'].rstrip('.') + '. ' + (('Commons description: ' + desc[:240]) if desc else '')).strip(), 'commons_title': t,
         'source': 'Wikimedia Commons', 'source_url': r['source_page'], 'original_url': r['url_original'], 'license': lic, 'license_url': lic_url(lic, r.get('license_url')),
         'attribution': clean_author(r.get('attribution_requested') or au) + ' / Wikimedia Commons / ' + lic, 'author': au, 'date': r.get('date'), 'width': w, 'height': h,
         'modifications': f"Resized from the original ({r.get('original_w')} x {r.get('original_h')} px) via the Commons {dw} px thumbnail" + (' to ' + str(max(w, h)) + ' px' if (w, h) != (dw, dh) else '') + ' and recompressed.'}
    if len(r.get('all_licenses') or []) > 1: a['license_note'] = 'Multi-licensed on Commons (' + ', '.join(r['all_licenses']) + '); used here under ' + lic + '.'
    if c.get('note'): a['note'] = c['note']
    assets.append(a)
json.dump({'assets': assets, 'species_rows': species_rows}, open(W + 'data/assembled.json', 'w'), indent=1, ensure_ascii=False)
tot = sum(os.path.getsize(PACK + a['file']) for a in assets)
k = collections.Counter((a['category'], a['kind']) for a in assets)
print(len(assets), 'image files', round(tot / 1e6, 2), 'MB', dict(k))
print('species', len(species_rows), 'with research', sum(r['has_research'] for r in species_rows), 'no photos:', [r['slug'] for r in species_rows if not r['photos']])
print('animals without cutout:', [r['slug'] for r in species_rows if r['folder'].startswith('wildlife') and not r['cutouts']])
print('no research:', [r['slug'] for r in species_rows if not r['has_research']])
