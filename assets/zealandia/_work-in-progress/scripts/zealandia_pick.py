"""Record chosen cutouts. Usage: zealandia_pick.py slug=idx:pose:faces[:note],...   (replace)   or   slug+=idx:pose:faces[:note],...   (add to existing)
idx is the cell number on the latest sheet for that slug. 'slug=' alone records that no candidate was good enough. slug-=pose removes one pose."""
import sys
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
idx = load('sheet_index.json', {}); P = load('picks.json', {})
for a in sys.argv[1:]:
    if '-=' in a:
        slug, pose = a.split('-='); P[slug] = [r for r in P.get(slug, []) if r['pose'] != pose]; print(slug, [(r['pose'], r['faces']) for r in P[slug]]); continue
    add = '+=' in a
    slug, rest = a.split('+=' if add else '=')
    assert slug in idx, slug
    rows = list(P.get(slug, [])) if add else []
    for it in [x for x in rest.split(',') if x]:
        parts = it.split(':'); i, pose, faces = parts[:3]; note = parts[3].replace('_', ' ') if len(parts) > 3 else None
        assert faces in ('left', 'right', 'front', 'back', 'top'), faces
        rows = [r for r in rows if r['pose'] != pose]
        rows.append({'photo_id': idx[slug][int(i) - 1], 'pose': pose, 'faces': faces, **({'note': note} if note else {})})
    assert len(rows) <= 3, (slug, 'more than 3 cutouts')
    P[slug] = rows
    print(slug, [(r['pose'], r['faces']) for r in rows])
save('picks.json', P)
