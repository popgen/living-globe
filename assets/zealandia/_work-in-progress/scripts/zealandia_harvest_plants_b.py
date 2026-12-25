"""Second look for plants and fungi: the best-voted openly licensed photos within 30 km (whole trees, flowers, fruit),
because the top local records are mostly seedlings from weeding surveys. Adds them to harvest.json (scope 'region30') and downloads 6 each."""
import sys, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from ratelimit import inat_get, inat_photo
H = load('harvest.json'); D = load('downloads.json'); B = load('plants_b.json', {})
for s in species():
    if is_animal(s) or s['slug'] in B: continue
    slug = s['slug']; v = H[slug]; have = {c['photo_id'] for c in v['cands']}; haveobs = {c['obs_id'] for c in v['cands']}
    try:
        j = inat_get(f"https://api.inaturalist.org/v1/observations?taxon_id={s['taxon_id']}&lat={LA}&lng={LO}&radius=30&quality_grade=research&photos=true&photo_license={LIC_Q}&order_by=votes&per_page=40&locale=en")
    except Exception as e:
        print(slug, 'ERR', repr(e)[:80], flush=True); continue
    new = []; users = {r_: 0 for r_ in []}
    for o in j['results']:
        g = (o.get('geojson') or {}).get('coordinates'); obsc = bool(o.get('obscured'))
        d = round(km(g[1], g[0]), 2) if g and not obsc else None
        for k, p in enumerate(o['photos'][:2]):
            if p['id'] in have or p.get('license_code') not in LIC or 'inaturalist-open-data' not in (p.get('url') or ''): continue
            have.add(p['id']); od = p.get('original_dimensions') or {}
            c = {'scope': 'near' if (d is not None and d <= NEAR_KM) else 'region30', 'obs': o['uri'], 'obs_id': o['id'], 'photo_rank': k, 'observed_on': o.get('observed_on'), 'place': o.get('place_guess'),
                 'obscured': obsc, 'lat': g[1] if g and not obsc else None, 'lng': g[0] if g and not obsc else None, 'km_from_site': d,
                 'near_site': bool(d is not None and d <= NEAR_KM), 'faves': o.get('faves_count'), 'observer': o['user']['login'], 'observer_name': o['user'].get('name'),
                 'license': p['license_code'], 'attribution': p['attribution'], 'photo_id': p['id'], 'url_square': p['url'], 'url_original': p['url'].replace('/square.', '/original.'),
                 'ow': od.get('width'), 'oh': od.get('height'), 'taxon_name': (o.get('taxon') or {}).get('name'), 'taxon_rank': (o.get('taxon') or {}).get('rank'), 'set': 'B'}
            v['cands'].append(c)
            if k == 0 and o['id'] not in haveobs and users.get(c['observer'], 0) < 2 and len(new) < 6 and (o.get('faves_count') or 0) >= 0:
                users[c['observer']] = users.get(c['observer'], 0) + 1; new.append(c)
    ids = []
    for c in new:
        u = c['url_square'].replace('/square.', '/large.'); ext = u.rsplit('.', 1)[-1].split('?')[0].lower()
        fn = f"large/{slug}/{c['photo_id']}.{'jpg' if ext in ('jpg', 'jpeg') else ext}"
        try:
            if not os.path.exists(WORK + fn): open(WORK + fn, 'wb').write(inat_photo(u))
            D[slug].append({'photo_id': c['photo_id'], 'file': fn, 'url_downloaded': u}); ids.append(c['photo_id'])
        except Exception as e: print('FAIL', slug, repr(e)[:60])
    B[slug] = ids
    save('harvest.json', H); save('downloads.json', D); save('plants_b.json', B)
    print(slug, len(ids), [c['faves'] for c in new], [c['km_from_site'] for c in new], flush=True)
print('DONE')
