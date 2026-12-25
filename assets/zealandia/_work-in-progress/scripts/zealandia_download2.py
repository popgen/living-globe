"""Top up cutout candidates. Usage: download2.py N slug [slug ...]  -> N more photos per species (not yet downloaded), appended to downloads.json."""
import sys, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from ratelimit import inat_photo
N = int(sys.argv[1]); H = load('harvest.json')
for slug in sys.argv[2:]:
    D = load('downloads.json')
    have = {r['photo_id'] for r in D.get(slug, [])}; users = {}
    cands = H[slug]['cands']; new = []
    for per_obs, ranks in ((3, (0,)), (4, (0, 1)), (99, (0, 1, 2))):
        for c in cands:
            if len(new) >= N: break
            if c['photo_id'] in have or c['photo_rank'] not in ranks or c in new: continue
            if users.get(c['observer'], 0) >= per_obs: continue
            if max(c.get('ow') or 9999, c.get('oh') or 9999) < 700: continue
            users[c['observer']] = users.get(c['observer'], 0) + 1; new.append(c)
    rows = []
    for c in new:
        u = c['url_square'].replace('/square.', '/large.'); ext = u.rsplit('.', 1)[-1].split('?')[0].lower()
        fn = f"large/{slug}/{c['photo_id']}.{'jpg' if ext in ('jpg', 'jpeg') else ext}"
        try:
            os.makedirs(WORK + f'large/{slug}', exist_ok=True)
            if not os.path.exists(WORK + fn): open(WORK + fn, 'wb').write(inat_photo(u))
            rows.append({'photo_id': c['photo_id'], 'file': fn, 'url_downloaded': u, 'pass': 2})
        except Exception as e: print('FAIL', slug, repr(e)[:60])
    D = load('downloads.json'); D.setdefault(slug, []).extend(rows); save('downloads.json', D)
    print(slug, '+', len(rows), 'total', len(D[slug]), flush=True)
