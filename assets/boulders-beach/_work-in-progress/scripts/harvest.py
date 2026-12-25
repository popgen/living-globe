#!/usr/bin/env python3
"""Boulders Beach: iNaturalist photo harvest. Near (3 km) -> region (150 km) -> anywhere.
Writes work/state/harvest.json (photo pool per species) and downloads candidate photos (large size) to work/dl/<slug>/<photo_id>.jpg"""
import sys, json, os, math, time
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_get, inat_photo

SITE = '/home/claude/packs/boulders-beach'
cfg = json.load(open(SITE + '/config.json')); S = json.load(open(SITE + '/species.json'))
LA, LO = cfg['lat'], cfg['lng']; NEAR = cfg['near_km']; REG = cfg['region_km']
LIC = 'cc0,cc-by,cc-by-sa'; OK = ('cc0', 'cc-by', 'cc-by-sa')
STATE = SITE + '/work/state/harvest.json'; DL = SITE + '/work/dl'
NO_CUT = {'rooikrans-gall-midge'}          # photos show plant galls, not the insect
N_CAND = {'african-penguin': 72}
def km(la, lo): return math.hypot((lo - LO) * 111.32 * math.cos(math.radians(LA)), (la - LA) * 110.57)
def is_animal(s): return s['folder'].startswith('wildlife') and s['slug'] not in NO_CUT

done = json.load(open(STATE)) if os.path.exists(STATE) else {}
def save():
    tmp = STATE + '.tmp'; json.dump(done, open(tmp, 'w'), indent=1); os.replace(tmp, STATE)

for s in S:
    slug, tid = s['slug'], s['taxon_id']
    if slug in done and done[slug].get('complete'): continue
    animal = is_animal(s); ncand = N_CAND.get(slug, 12) if animal else 6
    need = ncand + 46
    pool = []; seen = set(); totals = {}
    scopes = [('near', f'lat={LA}&lng={LO}&radius={NEAR}', 200 if slug == 'african-penguin' else 70),
              ('region', f'lat={LA}&lng={LO}&radius={REG}', 70),
              ('world', '', 60)]
    for scope, q, pp in scopes:
        if len(pool) >= need: break
        try:
            j = inat_get(f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&{q}&quality_grade=research&photos=true&photo_license={LIC}&order_by=votes&per_page={pp}&locale=en')
        except Exception as e:
            print(slug, scope, 'API FAIL', repr(e)[:100], flush=True); totals[scope] = None; continue
        totals[scope] = j.get('total_results')
        for o in j.get('results', []):
            g = (o.get('geojson') or {}).get('coordinates'); obsc = bool(o.get('obscured'))
            la = float(g[1]) if g and not obsc else None; lo = float(g[0]) if g and not obsc else None
            d = round(km(la, lo), 2) if la is not None else None
            for pos, p in enumerate(o.get('photos', [])[:2]):
                if p.get('license_code') not in OK or 'inaturalist-open-data' not in (p.get('url') or ''): continue
                if p['id'] in seen: continue
                seen.add(p['id'])
                dim = p.get('original_dimensions') or {}
                pool.append({'scope': scope, 'obs': o.get('uri'), 'obs_id': o['id'], 'observed_on': o.get('observed_on'), 'place': o.get('place_guess'),
                             'lat': la, 'lng': lo, 'km_from_site': d, 'obscured': obsc,
                             'near_site': (None if obsc else bool(d is not None and d <= NEAR)),
                             'observer': (o.get('user') or {}).get('login'), 'observer_name': (o.get('user') or {}).get('name'),
                             'license': p['license_code'], 'attribution': p.get('attribution'), 'photo_id': p['id'], 'url_square': p['url'],
                             'url_original': p['url'].replace('/square.', '/original.'), 'w': dim.get('width'), 'h': dim.get('height'),
                             'faves': o.get('faves_count'), 'pos': pos})
    # ---- choose download candidates: first photos of distinct observations, near first (pool order), limit per observer
    cands = []; per_user = {}
    def take(filter_fn, cap):
        for p in pool:
            if len(cands) >= ncand: return
            if p in cands or not filter_fn(p): continue
            if max(p.get('w') or 9999, p.get('h') or 9999) < 600: continue
            u = p['observer']
            if per_user.get(u, 0) >= cap: continue
            per_user[u] = per_user.get(u, 0) + 1; cands.append(p)
    cap = 5 if slug == 'african-penguin' else 3
    take(lambda p: p['pos'] == 0, cap); take(lambda p: True, cap); take(lambda p: True, 99)
    os.makedirs(f'{DL}/{slug}', exist_ok=True); got = []
    for p in cands:
        fn = f'{DL}/{slug}/{p["photo_id"]}.jpg'
        if not os.path.exists(fn):
            try:
                raw = inat_photo(p['url_square'].replace('/square.', '/large.'))
                open(fn + '.part', 'wb').write(raw); os.replace(fn + '.part', fn)
            except Exception as e:
                print(slug, 'photo fail', p['photo_id'], repr(e)[:80], flush=True); continue
        got.append(p['photo_id'])
    done[slug] = {'taxon_id': tid, 'folder': s['folder'], 'group': s['group'], 'common': s['common'], 'sci': s['sci'], 'animal': animal,
                  'totals_open_licence_obs': totals, 'pool': pool, 'candidates': got, 'complete': True}
    save()
    print(slug, 'totals', totals, 'pool', len(pool), 'near', sum(1 for p in pool if p['near_site']), 'cands', len(got), flush=True)
print('DONE', flush=True)
