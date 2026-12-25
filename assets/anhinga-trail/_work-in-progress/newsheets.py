"""Sheets of cutouts not yet viewed (tracks viewed photo ids in viewed.json). Usage: newsheets.py <prefix> [--init]"""
import json, sys, os
sys.path.insert(0, '/home/claude/packs/anhinga-trail/work')
from sheet import make_sheet
W = '/home/claude/packs/anhinga-trail/work'
C = json.load(open(W + '/cut.json')); H = json.load(open(W + '/harvest.json'))
V = json.load(open(W + '/viewed.json')) if os.path.exists(W + '/viewed.json') else {}
if '--init' in sys.argv:
    json.dump({s: [r['photo_id'] for r in rows] for s, rows in C.items()}, open(W + '/viewed.json', 'w')); print('init'); sys.exit()
items = []; fails = []
for s in H:
    rows = C.get(s, []); loc = [c for c in H[s]['cands'] if c.get('local')]; kof = {c['photo_id']: k for k, c in enumerate(loc)}
    for r in sorted(rows, key=lambda r: kof.get(r['photo_id'], 999)):
        if r['photo_id'] in V.get(s, []): continue
        V.setdefault(s, []).append(r['photo_id'])
        if r.get('ok'): items.append((f"{s[:11]} k{kof.get(r['photo_id'])} {r['w']}x{r['h']} t{r['touch']}", f"{W}/{r['png']}"))
        else: fails.append(f"{s} k{kof.get(r['photo_id'])}")
prefix = sys.argv[1]
for i in range(0, len(items), 30):
    print(make_sheet(items[i:i + 30], f'{W}/sheets/cut_{prefix}_{i // 30 + 1}.jpg', cols=6, cw=252, ch=190), f'cut_{prefix}_{i // 30 + 1}.jpg', len(items[i:i + 30]))
print('failed (no usable mask):', fails)
json.dump(V, open(W + '/viewed.json', 'w'))
