"""Query iNaturalist for openly licensed photos of every species: near the site, then the region, then anywhere.
Writes work/data/harvest.json: {slug: {taxon_id, local_open_obs, establishment, cands: [...]}}. Downloads nothing."""
import sys
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from ratelimit import inat_get

H = load('harvest.json', {})
SP = species()
# animals first (their cutouts are the slow step), then plants
order = [s for s in SP if is_animal(s)] + [s for s in SP if not is_animal(s)]
only = sys.argv[1:]
for s in order:
    slug, tid = s['slug'], s['taxon_id']
    if only and slug not in only: continue
    if slug in H and not only: continue
    animal = is_animal(s)
    want = 60 if animal else 48          # photos wanted in total (candidates + link-only list)
    cands, seen = [], set()
    local_total = None; est = None; region_total = None
    scopes = [('near', f'lat={LA}&lng={LO}&radius={NEAR_KM}', 100), ('region', f'lat={LA}&lng={LO}&radius={REGION_KM}', 100), ('world', '', 60)]
    for scope, q, pp in scopes:
        if scope == 'region' and len(cands) >= want: break
        if scope == 'world' and len(cands) >= (16 if animal else 6): break
        try:
            j = inat_get(f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&{q}&quality_grade=research&photos=true&photo_license={LIC_Q}&order_by=votes&per_page={pp}&locale=en&preferred_place_id=6803')
        except Exception as e:
            print(slug, scope, 'ERR', repr(e)[:100], flush=True); continue
        if scope == 'near': local_total = j['total_results']
        if scope == 'region': region_total = j['total_results']
        for o in j['results']:
            t = o.get('taxon') or {}
            if est is None and scope in ('near', 'region'):
                est = {'native': t.get('native'), 'introduced': t.get('introduced'), 'endemic': t.get('endemic'),
                       'preferred_establishment_means': t.get('preferred_establishment_means'),
                       'threatened': t.get('threatened'), 'place': 'New Zealand (iNaturalist place 6803)'}
            g = (o.get('geojson') or {}).get('coordinates'); obsc = bool(o.get('obscured'))
            d = round(km(g[1], g[0]), 2) if g and not obsc else None
            for k, p in enumerate(o['photos'][:3]):
                if p['id'] in seen or p.get('license_code') not in LIC or 'inaturalist-open-data' not in (p.get('url') or ''): continue
                seen.add(p['id'])
                od = p.get('original_dimensions') or {}
                cands.append({'scope': scope, 'obs': o['uri'], 'obs_id': o['id'], 'photo_rank': k, 'observed_on': o.get('observed_on'), 'place': o.get('place_guess'),
                              'obscured': obsc, 'lat': g[1] if g and not obsc else None, 'lng': g[0] if g and not obsc else None, 'km_from_site': d,
                              'near_site': bool(d is not None and d <= NEAR_KM), 'faves': o.get('faves_count'),
                              'observer': o['user']['login'], 'observer_name': o['user'].get('name'), 'license': p['license_code'], 'attribution': p['attribution'],
                              'photo_id': p['id'], 'url_square': p['url'], 'url_original': p['url'].replace('/square.', '/original.'),
                              'ow': od.get('width'), 'oh': od.get('height'), 'taxon_name': t.get('name'), 'taxon_rank': t.get('rank')})
    H[slug] = {'taxon_id': tid, 'folder': s['folder'], 'common': s['common'], 'sci': s['sci'], 'local_open_obs': local_total, 'region_open_obs': region_total,
               'establishment': est, 'cands': cands}
    n = lambda sc: sum(1 for c in cands if c['scope'] == sc)
    print(slug, tid, 'local_obs', local_total, 'photos near/region/world', n('near'), n('region'), n('world'), 'est', (est or {}).get('preferred_establishment_means'), flush=True)
    save('harvest.json', H)
print('DONE')
