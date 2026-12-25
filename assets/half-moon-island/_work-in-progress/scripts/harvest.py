"""Step 1: list openly licensed iNaturalist photo candidates per species: near the site, then the region, then anywhere."""
import sys, json, os, math
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_get
W = '/home/claude/packs/half-moon-island/'
cfg = json.load(open(W + 'config.json')); S = json.load(open(W + 'species.json')) + json.load(open(W + 'work/data/species_extra.json'))
LA, LO, NEAR, REG = cfg['lat'], cfg['lng'], cfg['near_km'], cfg['region_km']
LIC = 'cc0,cc-by,cc-by-sa'; OK = ('cc0', 'cc-by', 'cc-by-sa')
OUT = W + 'work/data/cands.json'
def km(la, lo):
    # great-circle distance (the site is at 62.6 S, so do it properly)
    p1, p2 = math.radians(LA), math.radians(la); dl = math.radians(lo - LO)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))
done = json.load(open(OUT)) if os.path.exists(OUT) else {}
BIG = {'chinstrap-penguin': 200, 'gentoo-penguin': 160}
for sp in S:
    slug, tid = sp['slug'], sp['taxon_id']
    if slug in done: continue
    animal = sp['folder'].startswith('wildlife')
    want = BIG.get(slug, 110 if animal else 60)
    cands = []; seen_obs = set(); seen_ph = set(); totals = {}
    for scope, q, pp in [('near', f'lat={LA}&lng={LO}&radius={NEAR}', min(200, want)), ('region', f'lat={LA}&lng={LO}&radius={REG}', min(200, want)), ('world', '', 80)]:
        if scope == 'world' and len(cands) >= (60 if animal else 44): break
        u = f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&{q}&quality_grade=research&photos=true&photo_license={LIC}&order_by=votes&per_page={pp}&locale=en'
        try: j = inat_get(u)
        except Exception as e:
            print(slug, scope, 'ERR', repr(e)[:100], flush=True); continue
        totals[scope] = j['total_results']
        for o in j['results']:
            if o['id'] in seen_obs: continue
            seen_obs.add(o['id'])
            g = (o.get('geojson') or {}).get('coordinates'); obsc = bool(o.get('obscured'))
            d = round(km(g[1], g[0]), 1) if g else None
            near = bool(g) and not obsc and d <= NEAR
            sc = 'near' if near else ('region' if (d is not None and d <= REG) else 'world')
            for k, p in enumerate(o['photos'][:3]):
                if p.get('license_code') not in OK or 'inaturalist-open-data' not in p['url'] or p['id'] in seen_ph: continue
                seen_ph.add(p['id'])
                dim = p.get('original_dimensions') or {}
                cands.append({'scope': sc, 'query_scope': scope, 'obs': o['uri'], 'obs_id': o['id'], 'observed_on': o.get('observed_on'), 'place': o.get('place_guess'),
                              'lat': g[1] if g and not obsc else None, 'lng': g[0] if g and not obsc else None, 'obscured': obsc, 'km_from_site': d if not obsc else None,
                              'observer': o['user']['login'], 'observer_name': o['user'].get('name'), 'license': p['license_code'], 'attribution': p['attribution'],
                              'photo_id': p['id'], 'photo_index_in_obs': k, 'url_square': p['url'], 'url_original': p['url'].replace('/square.', '/original.'),
                              'w': dim.get('width'), 'h': dim.get('height'), 'faves': o.get('faves_count', 0),
                              'obs_taxon': (o.get('taxon') or {}).get('name'), 'description': (o.get('description') or '')[:200]})
    done[slug] = {'taxon_id': tid, 'totals': totals, 'cands': cands}
    import collections
    print(slug, totals, len(cands), dict(collections.Counter(c['scope'] for c in cands)), flush=True)
    json.dump(done, open(OUT, 'w'), indent=1)
print('DONE')
