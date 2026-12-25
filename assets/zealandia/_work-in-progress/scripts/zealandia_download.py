"""Download candidate photos (iNaturalist 'large', 1024 px) for every harvested species.
Animals: about 12 cutout candidates. Plants and fungi: 6 reference candidates. Polls harvest.json until harvest is done."""
import sys, time, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from ratelimit import inat_photo

N_ANIMAL = int(os.environ.get('N_ANIMAL', 12)); N_PLANT = 6


def pick(cands, n, per_obs=2):
    """Top-voted first photos, nearest scope first, at most `per_obs` per observer; then fill with second photos."""
    out, users = [], {}
    for rank in (0, 1, 2):
        for c in cands:
            if len(out) >= n: return out
            if c['photo_rank'] != rank or c in out: continue
            if users.get(c['observer'], 0) >= per_obs: continue
            users[c['observer']] = users.get(c['observer'], 0) + 1
            out.append(c)
    return out


D = load('downloads.json', {})
idle = 0
while True:
    H = load('harvest.json', {})
    todo = [s for s in species() if s['slug'] in H and s['slug'] not in D]
    if not todo:
        if os.path.exists(DATA + 'harvest.done') or idle > 40: break
        idle += 1; time.sleep(15); continue
    idle = 0
    for s in todo:
        slug = s['slug']; v = H[slug]
        n = N_ANIMAL if is_animal(s) else N_PLANT
        rows = []
        os.makedirs(WORK + f'large/{slug}', exist_ok=True)
        for c in pick(v['cands'], n):
            u = c['url_square'].replace('/square.', '/large.')
            ext = u.rsplit('.', 1)[-1].split('?')[0].lower()
            fn = f"large/{slug}/{c['photo_id']}.{'jpg' if ext in ('jpg', 'jpeg') else ext}"
            try:
                if not os.path.exists(WORK + fn):
                    open(WORK + fn, 'wb').write(inat_photo(u))
                rows.append({'photo_id': c['photo_id'], 'file': fn, 'url_downloaded': u})
            except Exception as e:
                print('FAIL', slug, c['photo_id'], repr(e)[:80], flush=True)
        D[slug] = rows
        save('downloads.json', D)
        print(slug, len(rows), flush=True)
open(DATA + 'download.done', 'w').write('1')
print('DONE')
