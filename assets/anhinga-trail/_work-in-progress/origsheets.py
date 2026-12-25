"""Contact sheets of ORIGINAL candidate photos for animals: 13 per row; label = slug + k (index among downloaded candidates) + scope letter."""
import json, sys
sys.path.insert(0, '/home/claude/packs/anhinga-trail/work')
from sheet import make_sheet
W = '/home/claude/packs/anhinga-trail/work'
H = json.load(open(W + '/harvest.json'))
slugs = [s for s, v in H.items() if v['folder'].startswith('wildlife')]
rows = []
for s in slugs:
    loc = [c for c in H[s]['cands'] if c.get('local')]
    for i in range(0, len(loc), 13):
        rows.append([(f"{s[:9]} {i + k}{c['scope'][0]}", f"{W}/{c['local']}") for k, c in enumerate(loc[i:i + 13])])
n = 0
for i in range(0, len(rows), 5):
    items = []
    for r in rows[i:i + 5]:
        items += r + [('-', '/nonexistent')] * (13 - len(r))
    n += 1
    make_sheet(items, f'{W}/sheets/orig_{n:02d}.jpg', cols=13, cw=116, ch=118)
    print(n, sorted({x[0].split(' ')[0] for x in items if x[0] != '-'}))
