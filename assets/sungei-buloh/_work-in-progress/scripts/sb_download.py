"""Download candidate photos (iNaturalist 'large', max 1024 px) for cutouts and reference photos. Re-runnable; args: optional N for candidates per animal, optional slugs."""
import sys, json, os, io
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_photo
from PIL import Image
W = '/home/claude/packs/sungei-buloh/work/'
h = json.load(open(W + 'data/harvest.json'))
P = W + 'data/picks.json'
picks = json.load(open(P)) if os.path.exists(P) else {}
NA = int(sys.argv[1]) if len(sys.argv) > 1 else 12
NP = 8
only = set(sys.argv[2:])
for slug, v in h.items():
    if only and slug not in only: continue
    animal = v['folder'].startswith('wildlife'); n = NA if animal else NP
    have = picks.get(slug, [])
    if len(have) >= n: continue
    got = {p['photo_id'] for p in have}; per = {}
    for p in have: per[p['observer']] = per.get(p['observer'], 0) + 1
    order = []
    for cap, rank in [(2, 0), (4, 0), (99, 0), (99, 1), (99, 2)]:
        for c in v['cands']:
            if c['photo_rank'] != rank or c in order: continue
            if (c.get('w') and max(c['w'], c['h']) < 640): continue
            order.append((cap, c))
    seen = set()
    for cap, c in order:
        if len(have) >= n: break
        if c['photo_id'] in got or c['photo_id'] in seen: continue
        if per.get(c['observer'], 0) >= cap: continue
        seen.add(c['photo_id'])
        ext = c['url_square'].rsplit('.', 1)[-1].split('?')[0].lower()
        u = c['url_square'].replace('/square.', '/large.')
        d = W + f'photos/{slug}'; os.makedirs(d, exist_ok=True); fn = f'{d}/{c["photo_id"]}.jpg'
        try:
            raw = inat_photo(u); im = Image.open(io.BytesIO(raw)); im.load()
            im.convert('RGB').save(fn, quality=92)
        except Exception as e:
            print('  fail', slug, c['photo_id'], repr(e)[:80], flush=True); continue
        c = dict(c); c['local'] = fn; c['url_downloaded'] = u; c['url_original'] = c['url_square'].replace('/square.', '/original.'); c['lw'], c['lh'] = im.size
        have.append(c); got.add(c['photo_id']); per[c['observer']] = per.get(c['observer'], 0) + 1
    picks[slug] = have
    print(slug, len(have), 'near', sum(1 for p in have if p['near_site']), 'observers', len(per), flush=True)
    json.dump(picks, open(P + '.tmp', 'w'), indent=0, ensure_ascii=False); os.replace(P + '.tmp', P)
print('DONE', len(picks))
