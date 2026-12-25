"""Harvest openly licensed iNaturalist photos for every species: near the site, then the region, then anywhere.
Resumable: results in work/data/harvest.json. Downloads candidate photos (large size) to work/large/<slug>/<photo_id>.jpg."""
import sys, json, os, math, time, io
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_get, inat_photo
from PIL import Image
SITE = '/home/claude/packs/plitvice-lakes/'
W = SITE + 'work/'
cfg = json.load(open(SITE + 'config.json')); S = json.load(open(SITE + 'species.json'))
LA, LO = cfg['lat'], cfg['lng']; NEAR = cfg['near_km']; REG = cfg['region_km']
LIC = 'cc0,cc-by,cc-by-sa'; OKLIC = ('cc0', 'cc-by', 'cc-by-sa')
os.makedirs(W + 'data', exist_ok=True)
HJ = W + 'data/harvest.json'
done = json.load(open(HJ)) if os.path.exists(HJ) else {}

def km(la, lo):
    return math.hypot((lo - LO) * 111.32 * math.cos(math.radians(LA)), (la - LA) * 110.57)

# iNaturalist annotation ids
DEAD = 19; EVID_BAD = {23, 25, 26, 27, 28, 29, 30, 31, 32, 35}  # feather, scat, track, bone, molt, gall, egg, hair, leafmine, construction
STAGE_BAD = {4, 6, 7}  # pupa, larva, egg

def flags(o):
    f = []
    for a in o.get('annotations') or []:
        v = a.get('controlled_value_id')
        if v == DEAD: f.append('dead')
        if v in EVID_BAD: f.append('evidence')
        if v in STAGE_BAD: f.append('early-stage')
        if v == 8: f.append('juvenile')
        if v == 5: f.append('nymph')
    return f

def rows_from(j, scope, seen_obs, seen_photo):
    out = []
    for o in j['results']:
        if o['id'] in seen_obs: continue
        seen_obs.add(o['id'])
        g = (o.get('geojson') or {}).get('coordinates'); obsc = o.get('obscured')
        la = float(g[1]) if g and not obsc else None; lo = float(g[0]) if g and not obsc else None
        fl = flags(o)
        for idx, p in enumerate(o['photos'][:4]):
            if p['id'] in seen_photo or p.get('license_code') not in OKLIC or 'inaturalist-open-data' not in (p.get('url') or ''): continue
            seen_photo.add(p['id'])
            d = p.get('original_dimensions') or {}
            out.append({'scope': scope, 'obs': o['uri'], 'obs_id': o['id'], 'observed_on': o.get('observed_on'), 'place': o.get('place_guess'),
                        'lat': la, 'lng': lo, 'km_from_site': round(km(la, lo), 1) if la is not None else None,
                        'coords_obscured': bool(obsc), 'observer': o['user']['login'], 'license': p['license_code'], 'attribution': p['attribution'],
                        'photo_id': p['id'], 'url_square': p['url'], 'url_original': p['url'].replace('/square.', '/original.'),
                        'photo_index_in_obs': idx, 'faves': o.get('faves_count', 0), 'flags': fl, 'ow': d.get('width'), 'oh': d.get('height')})
    return out

order = [s for s in S if s['folder'].startswith('wildlife')] + [s for s in S if not s['folder'].startswith('wildlife')]
for sp in order:
    slug = sp['slug']
    if slug in done: continue
    tid = sp['taxon_id']; animal = sp['folder'].startswith('wildlife')
    NC = 14 if animal else 8          # candidates to download
    need = NC + 44
    seen_obs = set(); seen_photo = set(); rows = []; local_total = None; totals = {}
    for scope, q, pp in [('near', f'lat={LA}&lng={LO}&radius={NEAR}', 80), ('region', f'lat={LA}&lng={LO}&radius={REG}', 80), ('world', '', 60)]:
        firsts = sum(1 for r in rows if r['photo_index_in_obs'] == 0 and not r['flags'])
        if len(rows) >= need and firsts >= NC: break
        try:
            j = inat_get(f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&{q}&quality_grade=research&photos=true&photo_license={LIC}&order_by=votes&per_page={pp}&locale=en')
        except Exception as e:
            print(slug, scope, 'ERR', repr(e)[:100], flush=True); continue
        totals[scope] = j.get('total_results')
        if scope == 'near': local_total = j.get('total_results')
        rows += rows_from(j, scope, seen_obs, seen_photo)
    # candidates: first photo of distinct observations, unflagged first, nearest scope first, at most 3 per observer
    cands = []; per_user = {}
    def take(pred, cap):
        for r in rows:
            if len(cands) >= cap: break
            if r in cands or not pred(r): continue
            if per_user.get(r['observer'], 0) >= 3: continue
            per_user[r['observer']] = per_user.get(r['observer'], 0) + 1; cands.append(r)
    take(lambda r: r['photo_index_in_obs'] == 0 and not r['flags'], NC)
    take(lambda r: r['photo_index_in_obs'] == 1 and not r['flags'], NC)
    take(lambda r: r['photo_index_in_obs'] == 0 and r['flags'] in (['juvenile'], ['nymph']), NC)
    if not animal: take(lambda r: True, NC)
    os.makedirs(W + f'large/{slug}', exist_ok=True)
    got = []
    for r in cands:
        u = r['url_square'].replace('/square.', '/large.'); fn = W + f"large/{slug}/{r['photo_id']}.jpg"
        try:
            if not os.path.exists(fn):
                raw = inat_photo(u); im = Image.open(io.BytesIO(raw)).convert('RGB'); im.save(fn, quality=90)
            im = Image.open(fn); r['large_file'] = f"large/{slug}/{r['photo_id']}.jpg"; r['url_downloaded'] = u; r['lw'], r['lh'] = im.size; got.append(r)
        except Exception as e:
            print(slug, 'photo fail', r['photo_id'], repr(e)[:80], flush=True)
    gid = {r['photo_id'] for r in got}
    rest = [r for r in rows if r['photo_id'] not in gid]
    done[slug] = {'slug': slug, 'taxon_id': tid, 'folder': sp['folder'], 'group': sp['group'], 'common': sp['common'], 'sci': sp['sci'], 'local_records': sp.get('local_records'),
                  'open_licence_obs': totals, 'local_open_licence_obs': local_total, 'candidates': got, 'rest': rest}
    print(slug, totals, 'cands', len(got), [r['scope'][0] for r in got], 'rest', len(rest), flush=True)
    json.dump(done, open(HJ + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(HJ + '.tmp', HJ)
open(W + 'data/harvest.DONE', 'w').write('done')
print('DONE')
