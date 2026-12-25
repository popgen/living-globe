"""Choose up to 4 reference photos per animal: the source photo of every chosen cutout first, then the clearest other candidates
(different observers where possible, near-site first). Manual corrections in data/ref_manual.json: {slug: {"drop": [photo ids], "add": [photo ids]}}."""
import sys
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
H = load('harvest.json'); D = load('downloads.json'); C = load('cuts.json', {}); P = load('picks.json', {}); R = load('refs.json', {}); MAN = load('ref_manual.json', {})
only = sys.argv[1:]
for s in species():
    if not is_animal(s): continue
    slug = s['slug']
    if only and slug not in only: continue
    meta = {c['photo_id']: c for c in H[slug]['cands']}
    man = MAN.get(slug, {}); drop = set(man.get('drop', []))
    chosen = []
    for pid in [p['photo_id'] for p in P.get(slug, [])] + man.get('add', []):
        if pid not in chosen and pid not in drop: chosen.append(pid)
    def score(r):
        c = C.get(f"{slug}/{r['photo_id']}") or {}
        m = meta[r['photo_id']]
        ok = bool(c.get('ok')) and min(c.get('w', 0), c.get('h', 0)) >= 150
        return (0 if m['near_site'] else 1, 0 if ok else 1, c.get('touch', 4), -c.get('score', -9))
    rest = sorted([r for r in D.get(slug, []) if r['photo_id'] not in chosen and r['photo_id'] not in drop], key=score)
    users = {meta[p]['observer'] for p in chosen}
    for strict in (True, False):
        for r in rest:
            if len(chosen) >= 4: break
            if r['photo_id'] in chosen: continue
            if strict and meta[r['photo_id']]['observer'] in users: continue
            chosen.append(r['photo_id']); users.add(meta[r['photo_id']]['observer'])
    R[slug] = chosen[:4]
save('refs.json', R)
print('refs for', sum(1 for s in species() if is_animal(s) and R.get(s['slug'])), 'animal species')
