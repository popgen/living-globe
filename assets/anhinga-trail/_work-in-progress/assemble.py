"""Step 5a: build pack/wildlife, pack/vegetation, pack/environment, pack/features and assembled.json from the harvest, the cutouts,
the by-eye picks (picks.json, plant_picks.json, site_picks.json) and the research files."""
import sys, json, os, re, io, shutil, glob
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_photo
from PIL import Image
W = '/home/claude/packs/anhinga-trail/work'; SITE = '/home/claude/packs/anhinga-trail'; PACK = SITE + '/pack'
G = '/home/claude/globe/assets/wildlife/'
cfg = json.load(open(SITE + '/config.json')); S = json.load(open(SITE + '/species.json'))
H = json.load(open(W + '/harvest.json')); CUT = json.load(open(W + '/cut.json'))
PICKS = json.load(open(W + '/picks.json')) if os.path.exists(W + '/picks.json') else {}
PLANT = json.load(open(W + '/plant_picks.json'))
PRIO = json.load(open(W + '/cut_priority.json'))
UP = json.load(open(W + '/upgrade.json')) if os.path.exists(W + '/upgrade.json') else {}
GM = {x['id']: x for x in json.load(open(G + 'manifest.json'))}; GO = json.load(open(W + '/globe_obs.json'))
NEAR = cfg['near_km']
REF_PX, REF_Q_ANIMAL, REF_Q_PLANT, SITE_PX, SITE_Q = 720, 75, 72, 1200, 72   # chosen to keep the whole pack under 40 MB
LIC = {'cc0': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'), 'cc-by': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'),
       'cc-by-sa': ('CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/')}
for d in ['wildlife', 'vegetation', 'environment', 'features', 'references']:
    if os.path.isdir(f'{PACK}/{d}'): shutil.rmtree(f'{PACK}/{d}')
os.makedirs(W + '/photos/_extra', exist_ok=True)

def attribution(c):
    if c['license'] == 'cc0':
        return f"{c.get('observer_name') or c['observer']} ({c['observer']} on iNaturalist), no rights reserved (CC0)"
    return c['attribution']
def near(c): return bool(c.get('km_from_site') is not None and c['km_from_site'] <= NEAR) if not c.get('obscured') else (c['scope'] == 'near')
def taken_at(c):
    t = {'place': c.get('place'), 'lat': c.get('lat'), 'lng': c.get('lng'), 'km_from_site': c.get('km_from_site'), 'date': c.get('observed_on')}
    if c.get('obscured'): t['coordinates_obscured'] = True
    return t
def local_path(c):
    """Return a local 'large' copy of candidate c, downloading it if needed."""
    if c.get('local') and os.path.exists(f"{W}/{c['local']}"): return f"{W}/{c['local']}"
    ext = c['url_square'].rsplit('.', 1)[-1].split('?')[0].lower(); ext = 'jpg' if ext in ('jpeg', 'jpg') else ext
    p = f"{W}/photos/_extra/{c['photo_id']}.{ext}"
    if not os.path.exists(p): open(p, 'wb').write(inat_photo(c['url_square'].replace('/square.', '/large.')))
    return p
def globe_cand(g):
    """Candidate-style record for the source photo of a cutout already live in the app."""
    oid = re.search(r'(\d+)$', g['obs']).group(1); o = GO.get(oid)
    if not o: return None
    ph = [p for p in o['photos'] if p['photo_id'] == g['photo_id']]
    if not ph: return None
    p = ph[0]; km = o.get('km_from_site')
    return {'scope': 'near' if (km is not None and km <= NEAR) else 'region', 'obs': 'https://www.inaturalist.org/observations/' + oid, 'obs_id': int(oid), 'observed_on': o.get('observed_on'),
            'place': o.get('place'), 'lat': o.get('lat'), 'lng': o.get('lng'), 'km_from_site': km, 'obscured': o.get('lat') is None, 'observer': o['observer'], 'observer_name': o.get('observer_name'),
            'license': p['license'], 'attribution': p['attribution'], 'photo_id': p['photo_id'], 'url_square': p['url_square'], 'ow': p.get('ow'), 'oh': p.get('oh')}

assets = []; rows = []; problems = []
for s in S:
    slug, folder, common, sci, tid = s['slug'], s['folder'], s['common'], s['sci'], s['taxon_id']
    v = H[slug]; cat = folder.split('/')[0]; grp = folder.split('/')[1]; animal = cat == 'wildlife'
    loc = [c for c in v['cands'] if c.get('local')]; bypid = {c['photo_id']: c for c in v['cands']}
    pk = PICKS.get(slug, {}); d = f'{PACK}/{folder}/{slug}'; os.makedirs(d, exist_ok=True)
    species = {'common_name': common, 'scientific_name': sci, 'inat_taxon_id': tid}
    # ---- cutouts chosen by eye
    cuts = []
    for cp in pk.get('cutouts', []):
        if cp['from'] == 'globe':
            g = GM[cp['id']]; c = bypid.get(g['photo_id']) or globe_cand(g)
            if not c: problems.append(f'{slug}: no source record for globe cutout {cp["id"]}'); continue
            src_img = G + g['file']; mod = f"Background removed automatically, cropped to the animal, resized. Same cutout as assets/wildlife/{g['file']} already used in the app."
        else:
            c = loc[cp['k']]; key = f"{slug}/{c['photo_id']}"
            if key in UP and UP[key].get('ok') and not cp.get('no_upgrade'):
                src_img = f"{W}/{UP[key]['png']}"; mod = 'Background removed automatically (isnet-general-use) from a crop of the full-resolution original, cropped to the animal, resized.'
            else:
                r = [r for r in CUT.get(slug, []) if r['photo_id'] == c['photo_id'] and r.get('ok')]
                if not r: problems.append(f'{slug}: no cut for k{cp["k"]}'); continue
                src_img = f"{W}/{r[0]['png']}"; mod = 'Background removed automatically (isnet-general-use), cropped to the animal, resized.'
        cuts.append({'c': c, 'pose': cp['pose'], 'faces': cp['faces'], 'src_img': src_img, 'mod': mod, 'note': cp.get('note')})
    # ---- reference photos: cutout sources first, then explicit picks, then the by-eye priority list, then the rest
    refs = []
    def add(c):
        if len(refs) >= 4 or c is None or any(c['photo_id'] == r['photo_id'] for r in refs): return
        refs.append(c)
    ex = set(pk.get('exclude_refs', []))
    if animal:
        for k in pk.get('refs_first', []): add(loc[k])
        for cu in cuts:
            if not cu.get('skip_ref'): add(cu['c'])
        for k in pk.get('refs', []): add(loc[k])
        if not pk.get('refs_only'):
            per = {}
            for r in refs: per[r['observer']] = per.get(r['observer'], 0) + 1
            for k in PRIO.get(slug, []) + list(range(len(loc))):
                if len(refs) >= 4: break
                if k >= len(loc) or k in ex: continue
                c = loc[k]
                if per.get(c['observer'], 0) >= 2 or any(c['photo_id'] == r['photo_id'] for r in refs): continue
                per[c['observer']] = per.get(c['observer'], 0) + 1; add(c)
    else:
        for k in PLANT.get(slug, list(range(4))):
            if k < len(loc): add(loc[k])
    files = []; ref_file = {}
    for i, c in enumerate(refs, 1):
        try:
            im = Image.open(local_path(c)).convert('RGB')
        except Exception as e:
            problems.append(f'{slug}: ref photo {c["photo_id"]} failed {e!r}'); continue
        src_size = im.size; im.thumbnail((REF_PX, REF_PX)); fn = f'{folder}/{slug}/{slug}-{len(files) + 1}.jpg'; im.save(f'{PACK}/{fn}', quality=(REF_Q_ANIMAL if animal else REF_Q_PLANT), optimize=True)
        ln, lu = LIC[c['license']]; nr = near(c)
        where = c.get('place') or 'location not given'
        desc = f"{common} ({sci}). Photographed{(' on ' + c['observed_on']) if c.get('observed_on') else ''} at {where}"
        if c.get('km_from_site') is not None: desc += f", about {c['km_from_site']} km from the Anhinga Trail."
        elif c.get('obscured'): desc += ' (exact location hidden by iNaturalist).'
        else: desc += '.'
        if not nr: desc += ' Not taken at the site: from elsewhere in ' + ('south Florida.' if c['scope'] == 'region' else 'the species range.')
        a = {'file': fn, 'category': cat, 'group': grp, 'kind': 'photo', 'pose': None, 'faces': None, 'subject': common, 'species': species, 'location': None,
             'taken_near_site': nr, 'taken_at': taken_at(c), 'description': desc, 'source': 'iNaturalist', 'source_url': c['obs'],
             'original_url': c['url_square'].replace('/square.', '/original.'), 'license': ln, 'license_url': lu, 'attribution': attribution(c), 'author': c.get('observer_name') or c['observer'],
             'author_login': c['observer'], 'inat_photo_id': c['photo_id'], 'width': im.width, 'height': im.height,
             'modifications': f'Resized from the iNaturalist large size ({src_size[0]} x {src_size[1]} px) and recompressed.', 'derived_from': None}
        note = (pk.get('photo_notes') or {}).get(str(c['photo_id']))
        if note: a['note'] = note
        assets.append(a); files.append(a); ref_file[c['photo_id']] = fn
    cut_assets = []
    for cu in cuts:
        c = cu['c']; im = Image.open(cu['src_img']).convert('RGBA'); im.thumbnail((640, 640))
        fn = f"{folder}/{slug}/{slug}-cutout-{cu['pose']}.webp"; im.save(f'{PACK}/{fn}', 'WEBP', quality=90, method=6)
        ln, lu = LIC[c['license']]
        a = {'file': fn, 'category': cat, 'group': grp, 'kind': 'cutout', 'pose': cu['pose'], 'faces': cu['faces'], 'subject': common, 'species': species, 'location': None,
             'taken_near_site': near(c), 'taken_at': taken_at(c),
             'description': f"{common}, {cu['pose'].replace('-', ' ')}, facing {cu['faces']}: background removed (transparent) for placing, lighting and animating in a scene. Automatic cutout chosen by eye from a contact sheet; inspect edges before use.",
             'source': 'iNaturalist', 'source_url': c['obs'], 'original_url': c['url_square'].replace('/square.', '/original.'), 'license': ln, 'license_url': lu, 'attribution': attribution(c),
             'author': c.get('observer_name') or c['observer'], 'author_login': c['observer'], 'inat_photo_id': c['photo_id'], 'width': im.width, 'height': im.height,
             'modifications': cu['mod'], 'derived_from': ref_file.get(c['photo_id']) or c['url_square'].replace('/square.', '/original.')}
        if cu.get('note'): a['note'] = cu['note']
        assets.append(a); cut_assets.append(a)
    used = {a['inat_photo_id'] for a in files} | {a['inat_photo_id'] for a in cut_assets}
    order = {'near': 0, 'region': 1, 'world': 2}
    more = sorted([c for c in v['cands'] if c['photo_id'] not in used], key=lambda c: (order[c['scope']], c['km_from_site'] if c.get('km_from_site') is not None else 9e9))[:40]
    more = [{'scope': c['scope'], 'obs': c['obs'], 'observed_on': c.get('observed_on'), 'place': c.get('place'), 'km_from_site': c.get('km_from_site'), 'observer': c['observer'],
             'license': c['license'], 'attribution': attribution(c), 'photo_id': c['photo_id'], 'url_original': c['url_square'].replace('/square.', '/original.')} for c in more]
    rows.append({'slug': slug, 'folder': folder, 'group': grp, 'common': common, 'sci': sci, 'taxon_id': tid, 'local_records': s.get('local_records'),
                 'open_licence_obs': v.get('totals_open_licence'), 'photos': [a['file'] for a in files], 'photos_near': sum(1 for a in files if a['taken_near_site']),
                 'cutouts': [{'file': a['file'], 'pose': a['pose'], 'faces': a['faces'], 'width': a['width'], 'height': a['height'], 'derived_from': a['derived_from'],
                              'source_url': a['source_url'], 'license': a['license'], 'attribution': a['attribution'], 'taken_near_site': a['taken_near_site'], 'note': a.get('note')} for a in cut_assets],
                 'more': more, 'note': pk.get('note')})
# ---------------- site photos from Wikimedia Commons
com = json.load(open(W + '/commons.json')) if os.path.exists(W + '/commons.json') else {}
SP = json.load(open(W + '/site_picks.json')) if os.path.exists(W + '/site_picks.json') else {}
def clean_author(s):
    s = s or ''
    while True:
        t = re.sub(r'\.mw-parser-output[^{}]*\{[^{}]*\}', '', s)
        if t == s: break
        s = t
    return re.sub(r'\s+', ' ', s).strip()[:160] or 'unknown'
counters = {}
for t, r in com.items():
    if not r.get('file_ok') or not os.path.exists(f"{W}/site/{r['file']}"): continue
    sp = SP.get(t, {})
    if sp.get('drop') or (SP and t not in SP): continue
    folder = sp.get('folder', r['folder']); n = counters[folder] = counters.get(folder, 0) + 1
    fn = f"{folder}/{folder.split('/')[-1]}-{n:02d}.jpg"; os.makedirs(f'{PACK}/{folder}', exist_ok=True); sim = Image.open(f"{W}/site/{r['file']}").convert('RGB'); sim.thumbnail((SITE_PX, SITE_PX)); sim.save(f'{PACK}/{fn}', quality=SITE_Q, optimize=True)
    lic = (r.get('license') or '').strip(); au = clean_author(r.get('author'))
    lurl = r.get('license_url') or ('https://creativecommons.org/publicdomain/mark/1.0/' if lic.lower().startswith('public domain') else 'https://creativecommons.org/publicdomain/zero/1.0/' if 'CC0' in lic.upper() else None)
    desc = (r.get('commons_description') or '').strip(); desc = re.sub(r'^(English|Español|Deutsch|Français)\s*:\s*', '', desc)
    subject = sp.get('subject', r['topic'])
    a = {'file': fn, 'category': folder.split('/')[0], 'group': folder.split('/')[1], 'kind': 'photo', 'pose': None, 'faces': None, 'subject': subject, 'species': None,
         'location': sp.get('location'), 'taken_near_site': sp.get('at_site', True), 'taken_at': {'place': sp.get('place'), 'lat': r.get('lat'), 'lng': r.get('lng'), 'km_from_site': None, 'date': r.get('date')},
         'description': (subject + '. ' + (desc[:300] if desc else re.sub(r'\.(jpe?g|JPG)$', '', t))).strip(), 'commons_title': t,
         'source': 'Wikimedia Commons', 'source_url': r['source_page'], 'original_url': r['url_original'], 'license': lic, 'license_url': lurl,
         'attribution': (r.get('attribution_requested') or au) + ' / Wikimedia Commons / ' + lic, 'author': au, 'width': sim.width, 'height': sim.height,
         'modifications': f"Resized from the original ({r.get('original_w')} x {r.get('original_h')} px) via a Wikimedia thumbnail and recompressed.", 'derived_from': None}
    if len(r.get('licences_on_page') or []) > 1: a['license_note'] = 'Licences listed on the file page: ' + '; '.join(r['licences_on_page']) + '. Used here under ' + lic + '.'
    if sp.get('note'): a['note'] = sp['note']
    assets.append(a)
json.dump({'assets': assets, 'species_rows': rows, 'problems': problems}, open(W + '/assembled.json', 'w'), indent=1, ensure_ascii=False)
tot = sum(os.path.getsize(f"{PACK}/{a['file']}") for a in assets)
print(len(assets), 'assets', round(tot / 1e6, 1), 'MB; species', len(rows), '; cutouts', sum(len(r['cutouts']) for r in rows), 'in', sum(1 for r in rows if r['cutouts']), 'species; site photos', sum(1 for a in assets if a['source'] == 'Wikimedia Commons'))
print('no photos:', [r['slug'] for r in rows if not r['photos']])
print('animals without cutout:', [r['slug'] for r in rows if r['folder'].startswith('wildlife') and not r['cutouts']])
print('problems:', problems)
