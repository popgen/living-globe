"""Contact sheets of cutout candidates. Usage: cutsheets.py <prefix> slug [slug ...]
6 per row; label = slug, k (index among downloaded candidates, same k as the original-photo sheets), crop size, tN = edges touched."""
import json, sys
sys.path.insert(0, '/home/claude/packs/anhinga-trail/work')
from sheet import make_sheet
W = '/home/claude/packs/anhinga-trail/work'
C = json.load(open(W + '/cut.json')); H = json.load(open(W + '/harvest.json'))
prefix = sys.argv[1]; slugs = sys.argv[2:]
items = []
for s in slugs:
    only = None
    if ':' in s: s, ks = s.split(':'); only = {int(x) for x in ks.split(',')}
    loc = [c for c in H[s]['cands'] if c.get('local')]; kof = {c['photo_id']: k for k, c in enumerate(loc)}
    rows = sorted([r for r in C.get(s, []) if r.get('ok') and (only is None or kof.get(r['photo_id']) in only)], key=lambda r: kof.get(r['photo_id'], 999))
    for r in rows:
        items.append((f"{s[:11]} k{kof.get(r['photo_id'])} {r['w']}x{r['h']} t{r['touch']}", f"{W}/{r['png']}"))
if items: print(make_sheet(items, f'{W}/sheets/cut_{prefix}.jpg', cols=6, cw=252, ch=190), len(items))
