#!/usr/bin/env python3
"""Assemble the Boulders Beach pack from harvest state, cutout picks, Commons picks and the researchers' JSON.
Idempotent: rebuilds /home/claude/packs/boulders-beach/pack from scratch."""
import sys, json, os, re, csv, shutil, collections, datetime
sys.path.insert(0, '/home/claude/packs/boulders-beach/work/scripts')
from PIL import Image
import picks as P
Image.MAX_IMAGE_PIXELS = None

SITE = '/home/claude/packs/boulders-beach'; W = SITE + '/work'; PACK = SITE + '/pack/'; R = SITE + '/research/'
TODAY = '2026-12-24'
cfg = json.load(open(SITE + '/config.json')); S = json.load(open(SITE + '/species.json'))
H = json.load(open(W + '/state/harvest.json')); C = json.load(open(W + '/state/cutouts.json'))
NEAR, REG = cfg['near_km'], cfg['region_km']
LIC = {'cc0': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'), 'cc-by': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'),
       'cc-by-sa': ('CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/')}
REF_PX, REF_Q, CUT_PX, CUT_Q, SITE_PX, SITE_Q = 720, 78, 640, 84, 1280, 78      # sizes reduced from the spec maxima (800 px, 1400 px) to meet the 40 MB target
REF_PX_PLANT = 680
CAP = json.load(open(W + '/state/caps.json')) if os.path.exists(W + '/state/caps.json') else {'wildlife': 58, 'vegetation': 55, 'site': 165}   # per-file size caps in KB
import io, hashlib
CACHE = W + '/cache'; os.makedirs(CACHE, exist_ok=True)
def _key(*parts): return hashlib.sha1('|'.join(str(x) for x in parts).encode()).hexdigest()
def enc_jpeg(src, px, cap_kb, q_hi, path):
    """Resize src to at most px and save under cap_kb (cached by source file, size and settings). Returns (width, height, quality, original size)."""
    k = _key('jpg', src, os.path.getmtime(src), os.path.getsize(src), px, cap_kb, q_hi); cf = f'{CACHE}/{k}.jpg'; cm = f'{CACHE}/{k}.json'
    if os.path.exists(cf) and os.path.exists(cm):
        shutil.copy(cf, path); m = json.load(open(cm)); return m['w'], m['h'], m['q'], tuple(m['orig'])
    im = Image.open(src).convert('RGB'); orig = im.size; im.thumbnail((px, px)); im, q = save_capped(im, cf, cap_kb, q_hi)
    json.dump({'w': im.width, 'h': im.height, 'q': q, 'orig': orig}, open(cm, 'w')); shutil.copy(cf, path); return im.width, im.height, q, orig
def enc_webp(png, px, q, path):
    k = _key('webp', png, os.path.getmtime(png), os.path.getsize(png), px, q); cf = f'{CACHE}/{k}.webp'; cm = f'{CACHE}/{k}.json'
    if os.path.exists(cf) and os.path.exists(cm):
        shutil.copy(cf, path); m = json.load(open(cm)); return m['w'], m['h']
    im = Image.open(png).convert('RGBA'); im.thumbnail((px, px), Image.LANCZOS); im.save(cf, quality=q, method=6)
    json.dump({'w': im.width, 'h': im.height}, open(cm, 'w')); shutil.copy(cf, path); return im.width, im.height
def save_capped(im, path, cap_kb, q_hi):
    """Save a JPEG at the highest quality (q_hi down to 60) that fits under cap_kb; if even quality 60 is too big, shrink by 8% steps."""
    while True:
        for q in range(q_hi, 59, -3):
            buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
            if buf.tell() <= cap_kb * 1000: open(path, 'wb').write(buf.getvalue()); return im, q
        im = im.resize((round(im.width * 0.92), round(im.height * 0.92)), Image.LANCZOS)
GROUP_TITLES = [('wildlife/birds', 'Birds'), ('wildlife/mammals', 'Mammals'), ('wildlife/reptiles-amphibians', 'Reptiles'), ('wildlife/fish', 'Fish'),
                ('wildlife/invertebrates', 'Insects, spiders and scorpions'), ('wildlife/marine-and-other', 'Marine invertebrates'),
                ('vegetation/plants', 'Plants and green seaweeds'), ('vegetation/fungi-and-lichens', 'Kelps, brown seaweeds and a rust fungus')]

if os.path.exists(PACK): shutil.rmtree(PACK)
os.makedirs(PACK)

# ------------------------------------------------------------------ research
RFILES = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']
research = {}; res = {}; missing = []
for f in RFILES + ['place', 'atmosphere']:
    p = R + f + '.json'
    if not os.path.exists(p): missing.append(f + '.json'); continue
    try: res[f] = json.load(open(p, encoding='utf-8'))
    except Exception as e: missing.append(f + '.json (unreadable: ' + repr(e)[:60] + ')'); continue
by_tid, by_slug, by_sci = {}, {}, {}
for f in RFILES:
    for e in res.get(f, []):
        e['_file'] = f + '.json'
        if e.get('inat_taxon_id'): by_tid.setdefault(int(e['inat_taxon_id']), e)
        if e.get('slug'): by_slug.setdefault(e['slug'], e)
        if e.get('scientific_name'): by_sci.setdefault(e['scientific_name'].split(' (')[0].strip().lower(), e)
def find_research(tid, slug, sci):
    return by_tid.get(int(tid)) or by_slug.get(slug) or by_sci.get(sci.lower())

# ------------------------------------------------------------------ helpers
assets = []; species_rows = []
def md(s): return (str(s) if s is not None else '').replace('|', '/').replace('\n', ' ').strip()
def pool_of(slug): return {p['photo_id']: p for p in H[slug]['pool']}
def resolve(slug, ref):
    """candidate number (1-based) or 'eN' (pool index) -> photo id"""
    v = H[slug]
    if isinstance(ref, str) and ref.startswith('e'): return v['pool'][int(ref[1:])]['photo_id']
    return v['candidates'][int(ref) - 1]
def where(p):
    if p.get('near_site'): return f"about {p['km_from_site']} km from the centre of the Boulders colony"
    if p.get('km_from_site') is not None: return f"about {round(p['km_from_site'])} km from Boulders"
    return 'exact location hidden by iNaturalist (obscured coordinates)' if p.get('obscured') else 'distance from Boulders unknown'
def photo_asset(s, p, n):
    slug, folder = s['slug'], s['folder']; d = PACK + f'{folder}/{slug}'; os.makedirs(d, exist_ok=True)
    px = REF_PX if folder.startswith('wildlife') else REF_PX_PLANT
    fn = f'{folder}/{slug}/{slug}-{n}.jpg'; iw, ih, q_used, _ = enc_jpeg(f"{W}/dl/{slug}/{p['photo_id']}.jpg", px, CAP[folder.split('/')[0]], REF_Q, PACK + fn)
    ln, lu = LIC[p['license']]; near = p.get('near_site')
    desc = f"{s['common']} ({s['sci']}). Photographed {('on ' + p['observed_on'] + ' ') if p.get('observed_on') else ''}at {p.get('place') or 'a place not named by the observer'}, {where(p)}."
    if near is False: desc += ' Not taken at Boulders: ' + ('from elsewhere within 150 km (Cape Peninsula and south-western Cape).' if p['scope'] != 'world' else "from elsewhere in the species' range.")
    return {'file': fn, 'category': folder.split('/')[0], 'group': folder.split('/')[1], 'kind': 'photo', 'subject': s['common'],
            'species': {'common_name': s['common'], 'scientific_name': s['sci'], 'inat_taxon_id': s['taxon_id']}, 'location': None,
            'taken_near_site': near, 'taken_at': {'place': p.get('place'), 'lat': p.get('lat'), 'lng': p.get('lng'), 'km_from_site': p.get('km_from_site'), 'date': p.get('observed_on'), 'coordinates_obscured': bool(p.get('obscured'))},
            'description': desc, 'source': 'iNaturalist', 'source_url': p['obs'], 'original_url': p['url_original'], 'license': ln, 'license_url': lu,
            'attribution': p['attribution'], 'author': p.get('observer_name') or p['observer'], 'inat_login': p['observer'], 'inat_photo_id': p['photo_id'],
            'width': iw, 'height': ih, 'modifications': f'Resized from the iNaturalist large size to {iw} x {ih} px and recompressed (JPEG quality {q_used}).'}
POSE_TEXT = {'left': 'facing left', 'right': 'facing right', 'front': 'facing the viewer', 'back': 'seen from behind', 'top': 'seen from above'}
def cutout_asset(s, spec, p, shipped):
    slug, folder = s['slug'], s['folder']; ref, variant, pose, faces, note = spec; pid = p['photo_id']
    hi = f'{W}/cut/{slug}/{pid}-hi{"-group" if variant == "group" else ""}.png'
    rec = C[slug][str(pid)]; png = hi if os.path.exists(hi) else (rec['group']['png'] if variant == 'group' else rec['png'])
    fn = f'{folder}/{slug}/{slug}-cutout-{pose}.webp'; iw, ih = enc_webp(png, CUT_PX, CUT_Q, PACK + fn)
    ln, lu = LIC[p['license']]
    src_file = shipped.get(pid)
    desc = f"{s['common']}: {pose.replace('-', ' ')} pose, {POSE_TEXT.get(faces, faces)}, background removed (transparent) for placing in a scene." + (' ' + note if note else '') + ' Automatic cutout chosen and checked by eye on contact sheets; inspect edges before close-up use.'
    return {'file': fn, 'category': folder.split('/')[0], 'group': folder.split('/')[1], 'kind': 'cutout', 'pose': pose, 'faces': faces, 'subject': s['common'],
            'species': {'common_name': s['common'], 'scientific_name': s['sci'], 'inat_taxon_id': s['taxon_id']}, 'location': None,
            'taken_near_site': p.get('near_site'), 'taken_at': {'place': p.get('place'), 'lat': p.get('lat'), 'lng': p.get('lng'), 'km_from_site': p.get('km_from_site'), 'date': p.get('observed_on'), 'coordinates_obscured': bool(p.get('obscured'))},
            'description': desc, 'source': 'iNaturalist', 'source_url': p['obs'], 'original_url': p['url_original'], 'license': ln, 'license_url': lu,
            'attribution': p['attribution'], 'author': p.get('observer_name') or p['observer'], 'inat_login': p['observer'], 'inat_photo_id': pid,
            'width': iw, 'height': ih,
            'modifications': 'Background removed automatically (rembg, isnet-general-use) from the iNaturalist %s-size photo, cropped to the subject, resized to at most %d px, saved as WebP with transparency.' % ('original' if os.path.exists(hi) else 'large', CUT_PX),
            'derived_from': src_file or p['url_original'], 'derived_from_in_pack': bool(src_file), **({'note': note} if note else {})}

# ------------------------------------------------------------------ species
no_photo = []; no_cut = []
INAT_SITE_PIDS = {H['african-penguin']['pool'][i]['photo_id'] for i, *_ in P.INAT_SITE}
for s in S:
    slug, folder = s['slug'], s['folder']; v = H[slug]; pool = pool_of(slug); animal = folder.startswith('wildlife')
    d = PACK + f'{folder}/{slug}'; os.makedirs(d, exist_ok=True)
    cut_specs = P.CUTOUTS.get(slug, []) if animal else []
    cut_pids = [resolve(slug, c[0]) for c in cut_specs]
    # reference photos: explicit picks, else cutout sources then candidates from distinct observers
    if slug in P.PLANT_REFS: ref_pids = [resolve(slug, r) for r in P.PLANT_REFS[slug]]
    elif slug in P.ANIMAL_REFS: ref_pids = [resolve(slug, r) for r in P.ANIMAL_REFS[slug]]
    else:
        ref_pids = []; seen_u = set()
        for pid in list(dict.fromkeys(cut_pids)) + v['candidates']:
            if pid in ref_pids or len(ref_pids) >= 4: continue
            if pid not in cut_pids and pool[pid]['observer'] in seen_u: continue
            if pid not in cut_pids and slug in P.BAD_REFS and (v['candidates'].index(pid) + 1) in P.BAD_REFS[slug]: continue
            ref_pids.append(pid); seen_u.add(pool[pid]['observer'])
    ref_pids = [pid for pid in ref_pids if os.path.exists(f'{W}/dl/{slug}/{pid}.jpg')][:4]
    files = []; shipped = {}
    for n, pid in enumerate(ref_pids, 1):
        a = photo_asset(s, pool[pid], n)
        if slug in P.PHOTO_NOTES and pid in [resolve(slug, k) for k in P.PHOTO_NOTES[slug]]:
            a['note'] = [t for k, t in P.PHOTO_NOTES[slug].items() if resolve(slug, k) == pid][0]
        assets.append(a); files.append(a); shipped[pid] = a['file']
    cuts = []
    for spec, pid in zip(cut_specs, cut_pids):
        a = cutout_asset(s, spec, pool[pid], shipped); assets.append(a); cuts.append(a)
    used = set(ref_pids) | set(cut_pids) | (INAT_SITE_PIDS if slug == 'african-penguin' else set())
    rest = [p for p in v['pool'] if p['photo_id'] not in used]
    rest.sort(key=lambda p: (p['km_from_site'] is None, p['km_from_site'] if p['km_from_site'] is not None else 0))
    more = [{k: p.get(k) for k in ('scope', 'near_site', 'obs', 'observed_on', 'place', 'km_from_site', 'observer', 'license', 'attribution', 'photo_id', 'url_original')} for p in rest[:40]]
    for m in more: m['license'] = LIC[m['license']][0]
    e = find_research(s['taxon_id'], slug, s['sci'])
    info = {'slug': slug, 'common_name': s['common'], 'scientific_name': s['sci'], 'inat_taxon_id': s['taxon_id'], 'inat_url': f"https://www.inaturalist.org/taxa/{s['taxon_id']}",
            'group': s['group'], 'folder': f'{folder}/{slug}', 'research_grade_records_within_%d_km' % NEAR: s.get('local_records'),
            'openly_licensed_observations': v.get('totals_open_licence_obs'),
            'photos': [{k: a.get(k) for k in ('file', 'taken_near_site', 'taken_at', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'width', 'height', 'note') if a.get(k) is not None or k == 'taken_near_site'} for a in files],
            'cutouts': [{k: a.get(k) for k in ('file', 'pose', 'faces', 'derived_from', 'derived_from_in_pack', 'taken_near_site', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'width', 'height', 'note') if a.get(k) is not None} for a in cuts],
            'more_openly_licensed_photos': more,
            'research': {k: val for k, val in e.items() if not k.startswith('_')} if e else None, 'research_file': ('references/research/' + e['_file']) if e else None}
    for x in info['photos'] + info['cutouts']: x['file'] = x['file'].split('/')[-1]
    json.dump(info, open(d + '/info.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    species_rows.append({'folder': folder, 'slug': slug, 'common': s['common'], 'sci': s['sci'], 'tid': s['taxon_id'], 'records': s.get('local_records'), 'photos': files, 'cuts': cuts, 'research': e, 'more': len(more)})
    if not files: no_photo.append(slug)
    if animal and not cuts: no_cut.append(slug)

# ------------------------------------------------------------------ Commons site photos
ST = json.load(open(W + '/commons/site.json', encoding='utf-8')); MT = json.load(open(W + '/commons/meta.json', encoding='utf-8')) if os.path.exists(W + '/commons/meta.json') else {}
KEEP = json.load(open(W + '/commons/keep.json', encoding='utf-8'))
FEATURES = ['foxy-beach', 'foxy-beach-boardwalks', 'boulders-beach', 'granite-boulders', 'seaforth-beach', 'burghers-walk', 'windmill-beach', 'willis-walk', 'boulders-visitor-centre', 'penguin-nesting-areas', 'artificial-nest-boxes', 'fencing-and-penguin-monitors', 'waters-edge-beach']
TOPIC = {'foxy-beach': ('Foxy Beach, its viewing platforms and the penguin colony', 'foxy-beach'), 'foxy-beach-boardwalks': ('Boardwalks to Foxy Beach', 'foxy-beach-boardwalks'),
         'boulders-beach': ('Boulders Beach: sheltered coves between granite boulders', 'boulders-beach'), 'granite-boulders': ('The granite boulders', 'boulders-beach'),
         'seaforth-beach': ('Seaforth Beach', 'seaforth-beach'), 'burghers-walk': ("Burgher's Walk", 'burghers-walk'), 'windmill-beach': ('Windmill Beach', 'windmill-beach'), 'willis-walk': ('Willis Walk', 'willis-walk'),
         'boulders-visitor-centre': ('Visitor centre, entrance and signs', 'boulders-visitor-centre'), 'penguin-nesting-areas': ('Penguin nests: burrows and nests under the bush', 'penguin-nesting-areas'),
         'artificial-nest-boxes': ('Artificial nest boxes', 'penguin-nesting-areas'), 'fencing-and-penguin-monitors': ('Fences and railings', 'burghers-walk'),
         'false-bay': ('False Bay and the setting of the colony', 'false-bay-offshore'), 'surf-and-kelp': ('Surf, kelp beds and the kelp forest underwater', 'false-bay-offshore'),
         'light': ('Light: low sun, sunset and dusk on the shore', None), 'sea-haze-and-cloud': ('Sea haze and cloud', None), 'coastal-bush': ('Coastal bush behind the beaches', 'penguin-nesting-areas'),
         'granite-shore': ("Granite shore near Simon's Town (Poly Haven reference set)", None), 'waters-edge-beach': ("Water's Edge Beach", None)}
def pick_licence(m):
    """First in-policy licence on the file page (Creative Commons preferred over GFDL etc.), with a licence URL that matches it."""
    links = m.get('license_links') or []
    def url(frag, default):
        for l in links:
            if frag in l.lower(): return l
        return default
    for l in m.get('licenses') or []:
        if re.search(r'NC|ND', l): continue
        if re.match(r'^CC0', l): return 'CC0 1.0', url('publicdomain/zero', 'https://creativecommons.org/publicdomain/zero/1.0/')
        if re.match(r'^(Public domain|PD)', l, re.I): return 'Public domain', url('publicdomain/mark', 'https://creativecommons.org/publicdomain/mark/1.0/')
        mm = re.match(r'^CC[ -]BY(-SA)?[ -]([\d.]+)( [a-z]{2})?$', l, re.I)
        if mm:
            kind = 'by-sa' if mm.group(1) else 'by'; ver = mm.group(2); cc = (mm.group(3) or '').strip()
            name = 'CC BY' + ('-SA' if mm.group(1) else '') + ' ' + ver + (' ' + cc if cc else '')
            return name, url(f'/licenses/{kind}/{ver}', f'https://creativecommons.org/licenses/{kind}/{ver}/' + (cc + '/' if cc else ''))
    return None, None
site_skipped = []; counters = collections.Counter()
ppool = H['african-penguin']['pool']
for i, topic, cap, note in P.INAT_SITE:
    p = ppool[i]; src = f'{W}/inat_site/orig_{p["photo_id"]}.jpg'
    if not os.path.exists(src): src = f'{W}/inat_site/{p["photo_id"]}.jpg'
    if not os.path.exists(src): site_skipped.append((f'iNaturalist photo {p["photo_id"]}', 'image not downloaded')); continue
    cat = 'features' if topic in FEATURES else 'environment'; counters[topic] += 1; title, loc = TOPIC[topic]
    fn = f'{cat}/{topic}/{topic}-{counters[topic]:02d}.jpg'; os.makedirs(os.path.dirname(PACK + fn), exist_ok=True)
    iw, ih, q_used, (ow, oh) = enc_jpeg(src, SITE_PX, CAP['site'], SITE_Q, PACK + fn)
    ln, lu = LIC[p['license']]
    a = {'file': fn, 'category': cat, 'group': topic, 'kind': 'photo', 'subject': title, 'species': None, 'shows_species': ['African Penguin'], 'location': loc, 'taken_near_site': p.get('near_site'),
         'taken_at': {'place': p.get('place'), 'lat': p.get('lat'), 'lng': p.get('lng'), 'km_from_site': p.get('km_from_site'), 'date': p.get('observed_on'), 'coordinates_obscured': bool(p.get('obscured'))},
         'description': f"{cap}. Photographed {('on ' + p['observed_on'] + ' ') if p.get('observed_on') else ''}at {p.get('place') or 'a place not named by the observer'} (the observer's place label), {where(p)}. From an iNaturalist observation of African penguins.",
         'source': 'iNaturalist', 'source_url': p['obs'], 'original_url': p['url_original'], 'license': ln, 'license_url': lu, 'attribution': p['attribution'], 'author': p.get('observer_name') or p['observer'],
         'inat_login': p['observer'], 'inat_photo_id': p['photo_id'], 'width': iw, 'height': ih,
         'modifications': f'Resized from the iNaturalist original ({ow} x {oh} px) to {iw} x {ih} px and recompressed (JPEG quality {q_used}).', 'derived_from': None}
    if note: a['note'] = note
    assets.append(a)
for t, k in KEEP.items():
    r = ST.get(t); m = MT.get(t)
    if not r or not r.get('ok'): site_skipped.append((t, 'image not downloaded')); continue
    if not m or m.get('fail'): site_skipped.append((t, 'file page not fetched: ' + ((m or {}).get('fail') or 'not reached'))); continue
    lic, lurl = pick_licence(m)
    if not lic: site_skipped.append((t, 'licence not in policy: ' + ', '.join(m.get('licenses') or ['none found']))); continue
    topic = k['topic']; cat = 'features' if topic in FEATURES else 'environment'; counters[topic] += 1
    title, loc = TOPIC[topic]
    fn = f'{cat}/{topic}/{topic}-{counters[topic]:02d}.jpg'; os.makedirs(os.path.dirname(PACK + fn), exist_ok=True)
    iw, ih, q_used, _ = enc_jpeg(r['img'], SITE_PX, CAP['site'], SITE_Q, PACK + fn)
    au = re.sub(r'\s+', ' ', m.get('author') or '').strip()[:160] or 'unknown'
    desc = (m.get('commons_description') or '').strip(); LANGS = r'(?:English|Español|Deutsch|Français|Čeština|Nederlands|Português|Afrikaans|Italiano|Polski|Русский|Svenska|Català|العربية|中文|日本語)'
    me = re.search(r'English\s*:\s*(.*?)(?=\s+' + LANGS + r'\s*:|$)', desc)
    desc = me.group(1).strip() if me else re.sub(r'^' + LANGS + r'\s*:\s*', '', desc)
    ow, oh = (r.get('original_w') or m.get('original_w')), (r.get('original_h') or m.get('original_h'))
    a = {'file': fn, 'category': cat, 'group': topic, 'kind': 'photo', 'subject': title, 'species': None, 'location': loc, 'taken_near_site': None,
         'taken_at': {'place': None, 'lat': (m.get('geo') or [None, None])[0], 'lng': (m.get('geo') or [None, None])[1], 'km_from_site': None, 'date': m.get('date')},
         'description': (k.get('caption') or title) + '. ' + (('Commons description: ' + desc[:300]) if desc else 'Commons title: ' + re.sub(r'\.(jpe?g|JPG|png)$', '', t)),
         'commons_title': t, 'source': 'Wikimedia Commons', 'source_url': m['source_page'], 'original_url': m.get('url_original') or r['url_original'], 'license': lic, 'license_url': lurl,
         'attribution': f"{re.sub(r' Attribution$', '', m.get('attribution_requested') or '') or au} / Wikimedia Commons / {lic}", 'author': au, 'width': iw, 'height': ih,
         'modifications': f"Downloaded as the Commons {r['url_downloaded'].rsplit('/', 1)[-1].split('px-')[0]} px thumbnail of the original ({ow} x {oh} px); saved at {iw} x {ih} px (JPEG quality {q_used}).",
         'derived_from': None}
    if len([l for l in (m.get('licenses') or []) if l]) > 1: a['license_note'] = 'File page lists: ' + ', '.join(m['licenses']) + '. Used under ' + lic + '.'
    if k.get('note'): a['note'] = k['note']
    assets.append(a)

json.dump({'assets': assets, 'missing_research': missing, 'site_skipped': site_skipped, 'no_photo': no_photo, 'no_cut': no_cut,
           'species_rows': [{**r, 'photos': [a['file'] for a in r['photos']], 'cuts': [a['file'] for a in r['cuts']], 'research': bool(r['research'])} for r in species_rows]},
          open(W + '/state/assembled.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
tot = sum(os.path.getsize(PACK + a['file']) for a in assets)
print(len(assets), 'assets', round(tot / 1e6, 1), 'MB | species photos', sum(1 for a in assets if a['kind'] == 'photo' and a['category'] in ('wildlife', 'vegetation')), 'cutouts', sum(1 for a in assets if a['kind'] == 'cutout'),
      'site', sum(1 for a in assets if a['category'] in ('features', 'environment')))
print('missing research files:', missing); print('species without research:', [r['slug'] for r in species_rows if not r['research']])
print('no photos:', no_photo); print('animals without cutout:', no_cut); print('site skipped:', site_skipped)
