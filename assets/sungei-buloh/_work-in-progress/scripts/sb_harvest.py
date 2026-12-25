"""Step 1: list openly licensed iNaturalist photos per species: near the site, then the region, then anywhere."""
import sys, json, os, math
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_get
SITE = '/home/claude/packs/sungei-buloh/'
D = SITE + 'work/data/'
cfg = json.load(open(SITE + 'config.json')); S = json.load(open(SITE + 'species.json'))
LA, LO, NEAR, REG = cfg['lat'], cfg['lng'], cfg['near_km'], cfg['region_km']
def km(la, lo): return math.hypot((lo - LO) * 111.32 * math.cos(math.radians(LA)), (la - LA) * 110.57)
LIC = 'cc0,cc-by,cc-by-sa'; OK = ('cc0', 'cc-by', 'cc-by-sa')
P = D + 'harvest.json'
out = json.load(open(P)) if os.path.exists(P) else {}
for sp in S:
    slug, tid = sp['slug'], sp['taxon_id']
    if slug in out: continue
    animal = sp['folder'].startswith('wildlife')
    need = 64 if animal else 50
    cands = []; seen_obs = set(); seen_ph = set(); totals = {}
    for scope, q, pp in [('near', f'lat={LA}&lng={LO}&radius={NEAR}&', 100), ('region', f'lat={LA}&lng={LO}&radius={REG}&', 100), ('world', '', 80)]:
        if len({c['obs_id'] for c in cands}) >= need: break
        try:
            j = inat_get(f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&{q}quality_grade=research&photos=true&photo_license={LIC}&order_by=votes&per_page={pp}&locale=en')
        except Exception as e:
            print(slug, scope, 'ERR', repr(e)[:100], flush=True); totals[scope] = None; continue
        totals[scope] = j.get('total_results')
        for o in j['results']:
            if o['id'] in seen_obs: continue
            seen_obs.add(o['id'])
            g = (o.get('geojson') or {}).get('coordinates'); obsc = bool(o.get('obscured'))
            d = round(km(g[1], g[0]), 1) if g and not obsc else None
            for n, p in enumerate(o['photos'][:(3 if not animal else 2)]):
                if p['id'] in seen_ph or p.get('license_code') not in OK or 'inaturalist-open-data' not in (p.get('url') or ''): continue
                seen_ph.add(p['id']); od = p.get('original_dimensions') or {}
                cands.append({'scope': scope, 'obs': 'https://www.inaturalist.org/observations/%d' % o['id'], 'obs_id': o['id'], 'photo_rank': n,
                    'observed_on': o.get('observed_on'), 'place': o.get('place_guess'), 'obscured': obsc,
                    'lat': g[1] if g and not obsc else None, 'lng': g[0] if g and not obsc else None, 'km_from_site': d,
                    'near_site': bool(d is not None and d <= NEAR),
                    'observer': o['user']['login'], 'observer_name': o['user'].get('name') or o['user']['login'],
                    'faves': o.get('faves_count'), 'license': p['license_code'], 'attribution': p.get('attribution'),
                    'photo_id': p['id'], 'url_square': p['url'], 'w': od.get('width'), 'h': od.get('height')})
    out[slug] = {'taxon_id': tid, 'folder': sp['folder'], 'common': sp['common'], 'sci': sp['sci'], 'totals_open_licence': totals, 'cands': cands}
    print(slug, totals, 'cands', len(cands), 'obs', len({c['obs_id'] for c in cands}), 'near', sum(c['near_site'] for c in cands), flush=True)
    json.dump(out, open(P + '.tmp', 'w'), indent=0, ensure_ascii=False); os.replace(P + '.tmp', P)
print('DONE', len(out))
