"""Contact sheets of site photos not yet viewed (tracks titles in site_viewed.json)."""
import json, sys, os
sys.path.insert(0, '/home/claude/packs/anhinga-trail/work')
from sheet import make_sheet
W = '/home/claude/packs/anhinga-trail/work'
d = json.load(open(W + '/commons.json')); V = json.load(open(W + '/site_viewed.json')) if os.path.exists(W + '/site_viewed.json') else []
items = []; meta = []
for t, r in d.items():
    if not r.get('file_ok') or t in V: continue
    V.append(t); n = len(V)
    items.append((f"{n} {r['file'].split('/')[-1][:-4]}", f"{W}/site/{r['file']}")); meta.append(f"{n} | {r['file']} | {r['license']} | {(r.get('author') or '')[-50:]} | {t[:70]} | {(r.get('commons_description') or '')[:110]}")
pre = sys.argv[1]
for i in range(0, len(items), 20):
    print(make_sheet(items[i:i + 20], f'{W}/sheets/site_{pre}_{i // 20 + 1}.jpg', cols=5, cw=302, ch=210), f'site_{pre}_{i // 20 + 1}.jpg')
print('\n'.join(meta)); json.dump(V, open(W + '/site_viewed.json', 'w'))
