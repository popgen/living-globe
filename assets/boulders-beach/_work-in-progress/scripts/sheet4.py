#!/usr/bin/env python3
"""Flat grid of cut results (compact). Usage: sheet4.py out cell cols [--only-new FILE] slug slug ...  ; label = slug (short) #cand scope size; skips candidates listed in the 'seen' file and appends shown ones to it."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/boulders-beach/work'
H = json.load(open(W + '/state/harvest.json')); C = json.load(open(W + '/state/cutouts.json'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
out, cell, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); slugs = sys.argv[4:]
SEEN = W + '/state/seen.json'; seen = set(json.load(open(SEEN))) if os.path.exists(SEEN) else set()
items = []
for slug in slugs:
    v = H[slug]; pool = {p['photo_id']: p for p in v['pool']}
    for i, pid in enumerate(v['candidates'], 1):
        for tag in ('', '-hi'):
            r = C.get(slug, {}).get(str(pid) + tag); key = f'{slug}/{pid}{tag}'
            if not r or key in seen: continue
            p = pool[pid]; near = 'N' if p['near_site'] else p['scope'][0]
            items.append((key, r.get('png') if r.get('ok') else None, f'{slug[:17]} #{i}{tag} {near}', f't{sum(r["touch"])} {r["w"]}x{r["h"]}' if r.get('ok') else 'FAILED ' + str(r.get('why', ''))[:12]))
            if r.get('group'): items.append((key + 'g', r['group']['png'], f'{slug[:15]} #{i}g{tag} {near}', f'group n{r["group"]["n"]} {r["group"]["w"]}x{r["group"]["h"]}'))
per = cols * 7; n = 0
for s in range(0, len(items), per):
    chunk = items[s:s + per]; rows = (len(chunk) + cols - 1) // cols
    sh = Image.new('RGB', (cols * cell, rows * (cell + 34)), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for k, (key, path, l1, l2) in enumerate(chunk):
        x, y = (k % cols) * cell, (k // cols) * (cell + 34)
        d.text((x + 3, y + 1), l1, fill=(255, 255, 0), font=F); d.text((x + 3, y + 17), l2, fill=(255, 255, 255), font=F)
        if path:
            im = Image.open(path).convert('RGBA'); im.thumbnail((cell - 6, cell - 6))
            tile = Image.new('RGB', (cell, cell), (205, 80, 200)); tile.paste(im, ((cell - im.width) // 2, (cell - im.height) // 2), im); sh.paste(tile, (x, y + 34))
    n += 1; fn = f'{W}/sheets/{out}-{n}.jpg'; sh.save(fn, quality=82); print(fn, sh.size, len(chunk))
json.dump(sorted(seen | {i[0] for i in items}), open(SEEN, 'w'))
