"""Extra iNaturalist candidates for a species within a custom radius (appended to the end of its candidate list so earlier indices stay valid).
Usage: anhinga_extra.py slug radius_km n_download"""
import sys, json, os, math
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_get, inat_photo
W = '/home/claude/packs/anhinga-trail/work'
cfg = json.load(open(W + '/../config.json')); LA, LO = cfg['lat'], cfg['lng']
def km(la, lo): return math.hypot((lo - LO) * 111.32 * math.cos(math.radians(LA)), (la - LA) * 110.57)
slug, rad, n = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
H = json.load(open(W + '/harvest.json')); v = H[slug]; have = {c['photo_id'] for c in v['cands']}; haveobs = {c['obs_id'] for c in v['cands']}
j = inat_get(f"https://api.inaturalist.org/v1/observations?taxon_id={v['taxon_id']}&lat={LA}&lng={LO}&radius={rad}&quality_grade=research&photos=true&photo_license=cc0,cc-by,cc-by-sa&order_by=votes&per_page=60&locale=en")
print(slug, 'total within', rad, 'km:', j['total_results'])
new = []
for o in j['results']:
    g = (o.get('geojson') or {}).get('coordinates'); obsc = bool(o.get('obscured'))
    la = float(g[1]) if g and not obsc else None; lo = float(g[0]) if g and not obsc else None
    for i, p in enumerate((o.get('photos') or [])[:2]):
        if p.get('license_code') not in ('cc0', 'cc-by', 'cc-by-sa') or 'inaturalist-open-data' not in (p.get('url') or '') or p['id'] in have: continue
        have.add(p['id']); od = p.get('original_dimensions') or {}
        d = round(km(la, lo), 1) if la is not None else None
        new.append({'scope': 'near' if (d is not None and d <= cfg['near_km']) else 'region', 'obs': 'https://www.inaturalist.org/observations/%d' % o['id'], 'obs_id': o['id'], 'observed_on': o.get('observed_on'), 'place': o.get('place_guess'),
                    'lat': la, 'lng': lo, 'km_from_site': d, 'obscured': obsc, 'observer': o['user']['login'], 'observer_name': o['user'].get('name'), 'license': p['license_code'],
                    'attribution': p['attribution'], 'photo_id': p['id'], 'photo_index_in_obs': i, 'url_square': p['url'], 'ow': od.get('width'), 'oh': od.get('height'), 'faves': o.get('faves_count', 0), 'extra_query_km': rad})
got = 0; os.makedirs(f'{W}/photos/{slug}', exist_ok=True)
for c in new:
    if got >= n or c['photo_index_in_obs'] != 0: continue
    ext = c['url_square'].rsplit('.', 1)[-1].split('?')[0].lower(); ext = 'jpg' if ext in ('jpeg', 'jpg') else ext
    try:
        open(f"{W}/photos/{slug}/{c['photo_id']}.{ext}", 'wb').write(inat_photo(c['url_square'].replace('/square.', '/large.'))); c['local'] = f"photos/{slug}/{c['photo_id']}.{ext}"; got += 1
    except Exception as e: print('dl fail', c['photo_id'], repr(e)[:60])
H = json.load(open(W + '/harvest.json')); H[slug]['cands'] += new
json.dump(H, open(W + '/harvest.json.tmp', 'w'), ensure_ascii=False); os.replace(W + '/harvest.json.tmp', W + '/harvest.json')
loc = [c for c in H[slug]['cands'] if c.get('local')]
for k, c in enumerate(loc):
    if c.get('extra_query_km'): print(k, c['km_from_site'], c['place'], c['observed_on'], c['license'], c['ow'], c['oh'])
