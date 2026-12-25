#!/usr/bin/env python3
"""Cutout sheets from whatever has been cut. Usage: sheet3.py out-name [cell] [cols] slug[:extras|:group|:all] ...   Labels: candidate number or eN (pool index); N near, r region, w world; t = edges touched."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/boulders-beach/work'
H = json.load(open(W + '/state/harvest.json')); C = json.load(open(W + '/state/cutouts.json'))
try: EX = json.load(open(W + '/state/extra.json'))
except Exception: EX = {}
BG = (205, 80, 200); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
args = sys.argv[1:]; out = args.pop(0); cell = int(args.pop(0)) if args[0].isdigit() else 256; cols = int(args.pop(0)) if args[0].isdigit() else 6
blocks = []
for a in args:
    slug, mode = (a.split(':') + ['cands'])[:2]; v = H[slug]; cu = C.get(slug, {}); pool = {p['photo_id']: p for p in v['pool']}; idx = {p['photo_id']: i for i, p in enumerate(v['pool'])}
    items = []
    seq = [(str(i + 1), pid) for i, pid in enumerate(v['candidates'])] if mode in ('cands', 'group', 'all') else []
    if mode in ('extras', 'all', 'group'): seq += [(f'e{idx[pid]}', pid) for pid in EX.get(slug, [])]
    for lab, pid in seq:
        r = cu.get(str(pid))
        if not r: continue
        p = pool[pid]; near = 'N' if p['near_site'] else p['scope'][0]
        if mode == 'group':
            if r.get('group'): items.append((r['group']['png'], f'{lab}g {near} n{r["group"]["n"]} {r["group"]["w"]}x{r["group"]["h"]}'))
        elif r.get('ok'): items.append((r['png'], f'{lab} {near} t{sum(r["touch"])} {r["w"]}x{r["h"]}'))
        else: items.append((None, f'{lab} x'))
    blocks.append((f'{slug}  {v["common"]} ({v["sci"]})' + (' GROUP variants' if mode == 'group' else ''), items))
rows = sum((len(it) + cols - 1) // cols for _, it in blocks); Hh = rows * (cell + 20) + 22 * len(blocks)
sh = Image.new('RGB', (cols * cell, max(Hh, 40)), (0, 0, 0)); d = ImageDraw.Draw(sh); y = 0
for title, items in blocks:
    d.text((5, y + 3), title, fill=(255, 255, 0), font=F); y += 22
    for k, (path, label) in enumerate(items):
        x = (k % cols) * cell; yy = y + (k // cols) * (cell + 20)
        d.rectangle([x, yy, x + cell - 1, yy + 19], fill=(30, 30, 30)); d.text((x + 4, yy + 2), label, fill=(255, 255, 255), font=F)
        if path:
            im = Image.open(path).convert('RGBA'); im.thumbnail((cell - 6, cell - 6))
            tile = Image.new('RGB', (cell, cell), BG); tile.paste(im, ((cell - im.width) // 2, (cell - im.height) // 2), im); sh.paste(tile, (x, yy + 20))
    y += ((len(items) + cols - 1) // cols) * (cell + 20)
fn = f'{W}/sheets/{out}.jpg'; sh.save(fn, quality=82); print(fn, sh.size)
