"""Step 1: iNaturalist candidates for every species (near site, then region, then anywhere) and downloads of the
first N candidate photos at 'large' size into work/photos/<slug>/<photo_id>.<ext>. Resumable: harvest.json keyed by slug."""
import sys, json, os, math, time, re
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_get, inat_photo
W = '/home/claude/packs/anhinga-trail/work'
cfg = json.load(open(W + '/../config.json')); S = json.load(open(W + '/../species.json'))
LA, LO = cfg['lat'], cfg['lng']; NEAR = cfg['near_km']; REG = cfg['region_km']
LIC = 'cc0,cc-by,cc-by-sa'; OK = ('cc0', 'cc-by', 'cc-by-sa')
SIGNATURE = ['american-alligator', 'anhinga', 'great-blue-heron', 'great-egret', 'wood-stork', 'purple-gallinule',
             'double-crested-cormorant', 'florida-red-bellied-cooter', 'florida-softshell-turtle', 'florida-gar',
             'eastern-lubber-grasshopper', 'halloween-pennant', 'eastern-pondhawk', 'blue-dasher', 'white-ibis',
             'green-heron', 'tricolored-heron', 'little-blue-heron', 'black-vulture', 'turkey-vulture',
             'swallow-tailed-kite', 'red-shouldered-hawk']
def km(la, lo): return math.hypot((lo - LO) * 111.32 * math.cos(math.radians(LA)), (la - LA) * 110.57)
HP = W + '/harvest.json'
H = json.load(open(HP)) if os.path.exists(HP) else {}
def order(s):
    animal = s['folder'].startswith('wildlife')
    return (0 if s['slug'] in SIGNATURE else 1 if animal else 2, )
def dl(args):
    url, path = args
    if os.path.exists(path) and os.path.getsize(path) > 2000: return True
    try:
        b = inat_photo(url)
        open(path, 'wb').write(b); return True
    except Exception as e:
        return False
for s in sorted(S, key=order):
    slug = s['slug']; tid = s['taxon_id']; animal = s['folder'].startswith('wildlife')
    if slug in H and H[slug].get('done'): continue
    ncand = (26 if slug in SIGNATURE else 15) if animal else 9
    need = ncand + 60
    cands = []; seen_obs = set(); seen_ph = set(); totals = {}
    for scope, q, pp in [('near', f'lat={LA}&lng={LO}&radius={NEAR}', 120), ('region', f'lat={LA}&lng={LO}&radius={REG}', 100), ('world', '', 80)]:
        if len(cands) >= need: break
        try:
            j = inat_get(f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&{q}&quality_grade=research&photos=true&photo_license={LIC}&order_by=votes&per_page={pp}&locale=en')
        except Exception as e:
            print(slug, scope, 'ERR', repr(e)[:100], flush=True); continue
        totals[scope] = j.get('total_results')
        for o in j['results']:
            if o['id'] in seen_obs: continue
            seen_obs.add(o['id'])
            g = (o.get('geojson') or {}).get('coordinates'); obsc = bool(o.get('obscured'))
            la = float(g[1]) if g and not obsc else None; lo = float(g[0]) if g and not obsc else None
            for n, p in enumerate(o.get('photos') or []):
                if n >= 3: break
                if p.get('license_code') not in OK or 'inaturalist-open-data' not in (p.get('url') or ''): continue
                if p['id'] in seen_ph: continue
                seen_ph.add(p['id'])
                od = p.get('original_dimensions') or {}
                cands.append({'scope': scope, 'obs': 'https://www.inaturalist.org/observations/%d' % o['id'], 'obs_id': o['id'], 'observed_on': o.get('observed_on'),
                              'place': o.get('place_guess'), 'lat': la, 'lng': lo, 'km_from_site': round(km(la, lo), 1) if la is not None else None,
                              'obscured': obsc, 'observer': o['user']['login'], 'observer_name': o['user'].get('name'), 'license': p['license_code'], 'attribution': p['attribution'],
                              'photo_id': p['id'], 'photo_index_in_obs': n, 'url_square': p['url'], 'ow': od.get('width'), 'oh': od.get('height'),
                              'faves': o.get('faves_count', 0)})
    # choose which to download: first photo of each observation, at most 3 per observer, in API order (scope, then votes)
    per = {}; pick = []
    for c in cands:
        if c['photo_index_in_obs'] != 0: continue
        if per.get(c['observer'], 0) >= (3 if slug in SIGNATURE else 2): continue
        per[c['observer']] = per.get(c['observer'], 0) + 1; pick.append(c)
        if len(pick) >= ncand: break
    if len(pick) < ncand:  # allow second photos / more per observer
        for c in cands:
            if c in pick: continue
            pick.append(c)
            if len(pick) >= ncand: break
    d = f'{W}/photos/{slug}'; os.makedirs(d, exist_ok=True); jobs = []
    for c in pick:
        ext = c['url_square'].rsplit('.', 1)[-1].split('?')[0].lower(); ext = 'jpg' if ext in ('jpeg', 'jpg') else ext
        c['local'] = f'photos/{slug}/{c["photo_id"]}.{ext}'; c['url_large'] = c['url_square'].replace('/square.', '/large.')
        jobs.append((c['url_large'], f'{W}/{c["local"]}'))
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(dl, jobs))
    for c, ok in zip(pick, res):
        if not ok: c['local'] = None
    H[slug] = {'slug': slug, 'taxon_id': tid, 'folder': s['folder'], 'group': s['group'], 'common': s['common'], 'sci': s['sci'], 'local_records': s.get('local_records'),
               'totals_open_licence': totals, 'cands': cands, 'done': True}
    json.dump(H, open(HP + '.tmp', 'w'), ensure_ascii=False); os.replace(HP + '.tmp', HP)
    print(slug, 'totals', totals, 'cands', len(cands), 'downloaded', sum(1 for c in pick if c.get('local')), flush=True)
# source observations of the 30 cutouts already live in the app
GP = W + '/globe_obs.json'
if not os.path.exists(GP):
    gm = json.load(open('/home/claude/globe/assets/wildlife/manifest.json'))
    ids = sorted({re.search(r'(\d+)$', x['obs']).group(1) for x in gm})
    j = inat_get('https://api.inaturalist.org/v1/observations?id=' + ','.join(ids) + '&per_page=60&locale=en')
    out = {}
    for o in j['results']:
        g = (o.get('geojson') or {}).get('coordinates'); obsc = bool(o.get('obscured'))
        la = float(g[1]) if g and not obsc else None; lo = float(g[0]) if g and not obsc else None
        out[str(o['id'])] = {'obs_id': o['id'], 'observed_on': o.get('observed_on'), 'place': o.get('place_guess'), 'lat': la, 'lng': lo,
                             'km_from_site': round(km(la, lo), 1) if la is not None else None, 'observer': o['user']['login'], 'observer_name': o['user'].get('name'),
                             'photos': [{'photo_id': p['id'], 'license': p.get('license_code'), 'attribution': p.get('attribution'), 'url_square': p.get('url'),
                                         'ow': (p.get('original_dimensions') or {}).get('width'), 'oh': (p.get('original_dimensions') or {}).get('height')} for p in o.get('photos') or []]}
    json.dump(out, open(GP, 'w'), indent=1, ensure_ascii=False)
    print('globe obs', len(out), flush=True)
print('DONE', flush=True)
