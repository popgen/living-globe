import json, sys
sys.path.insert(0, '/home/claude/packs/anhinga-trail/work')
from sheet import make_sheet
W = '/home/claude/packs/anhinga-trail/work'
H = json.load(open(W + '/harvest.json'))
which = sys.argv[1]  # 'plants' or 'animals'
slugs = [s for s, v in H.items() if (v['folder'].startswith('vegetation')) == (which == 'plants')]
per = int(sys.argv[2]) if len(sys.argv) > 2 else 9
rows_per_sheet = int(sys.argv[3]) if len(sys.argv) > 3 else 4
n = 0
for i in range(0, len(slugs), rows_per_sheet):
    items = []
    for s in slugs[i:i + rows_per_sheet]:
        loc = [c for c in H[s]['cands'] if c.get('local')][:per]
        for k in range(per):
            if k < len(loc):
                c = loc[k]; items.append((f"{s[:13]} {k}{c['scope'][0]}", f"{W}/{c['local']}"))
            else: items.append(('-', '/nonexistent'))
    n += 1
    print(make_sheet(items, f'{W}/sheets/ref_{which}_{n:02d}.jpg', cols=per, cw=1512 // per, ch=150), slugs[i:i + rows_per_sheet])
