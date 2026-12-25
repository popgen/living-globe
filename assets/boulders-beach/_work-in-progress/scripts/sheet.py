#!/usr/bin/env python3
"""Contact sheets of cutout candidates. Usage: sheet.py <slug>[,<slug>...] [cols] [cell] [per_sheet]  -> work/sheets/cand-<slug>-<n>.jpg"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/boulders-beach/work'
H = json.load(open(W + '/state/harvest.json')); C = json.load(open(W + '/state/cutouts.json'))
BG = (205, 80, 200)
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except Exception: F = ImageFont.load_default()
def cell_img(path, cell, label, bg=BG):
    c = Image.new('RGB', (cell, cell + 20), (30, 30, 30))
    try:
        im = Image.open(path)
        if im.mode != 'RGBA': im = im.convert('RGBA')
        im.thumbnail((cell - 6, cell - 6))
        tile = Image.new('RGB', (cell, cell), bg); tile.paste(im, ((cell - im.width) // 2, (cell - im.height) // 2), im)
        c.paste(tile, (0, 20))
    except Exception as e:
        label += ' ERR'
    ImageDraw.Draw(c).text((4, 2), label, fill=(255, 255, 255), font=F)
    return c
def sheets(slug, cols=6, cell=256, per=12, variant=None):
    v = H[slug]; cu = C.get(slug, {}); pool = {p['photo_id']: p for p in v['pool']}; items = []
    for i, pid in enumerate(v['candidates'], 1):
        r = cu.get(str(pid))
        if r is None: continue
        p = pool[pid]; near = 'N' if p['near_site'] else ('r' if p['scope'] == 'region' else ('w' if p['scope'] == 'world' else '?'))
        if variant == 'group':
            if r.get('group'): items.append((r['group']['png'], f'{i}g {near} n{r["group"]["n"]} t{sum(r["group"]["touch"])}'))
        elif r.get('ok'): items.append((r['png'], f'{i} {near} t{sum(r["touch"])} {r["w"]}x{r["h"]}'))
        else: items.append((None, f'{i} x {r.get("why","")[:8]}'))
    out = []
    for s in range(0, len(items), per):
        chunk = items[s:s + per]; rows = (len(chunk) + cols - 1) // cols
        sh = Image.new('RGB', (cols * cell, rows * (cell + 20) + 24), (0, 0, 0))
        ImageDraw.Draw(sh).text((6, 3), f'{slug}  {v["common"]} ({v["sci"]})  cands {s + 1}-{s + len(chunk)}' + (' GROUP' if variant else ''), fill=(255, 255, 0), font=F)
        for k, (path, label) in enumerate(chunk):
            sh.paste(cell_img(path, cell, label), ((k % cols) * cell, 24 + (k // cols) * (cell + 20)))
        fn = f'{W}/sheets/cand-{slug}{"-group" if variant else ""}-{s // per + 1}.jpg'; sh.save(fn, quality=82); out.append(fn)
    return out
if __name__ == '__main__':
    slugs = sys.argv[1].split(','); cols = int(sys.argv[2]) if len(sys.argv) > 2 else 6; cell = int(sys.argv[3]) if len(sys.argv) > 3 else 256; per = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    for s in slugs:
        if s.endswith(':group'): print(sheets(s[:-6], cols, cell, per, 'group'))
        else: print(sheets(s, cols, cell, per))
