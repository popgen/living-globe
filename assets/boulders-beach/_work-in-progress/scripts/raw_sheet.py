#!/usr/bin/env python3
"""Raw candidate photo sheets for animals: 12 candidates per species (2 rows x 6), several species per image. Usage: raw_sheet.py per_image cell"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/boulders-beach/work'
H = json.load(open(W + '/state/harvest.json'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
per = int(sys.argv[1]); cell = int(sys.argv[2]); cols = 6
skip = {'african-penguin', 'kelp-gull', 'cape-cormorant'}
slugs = [s for s, v in H.items() if v['animal'] and s not in skip]
for s0 in range(0, len(slugs), per):
    chunk = slugs[s0:s0 + per]; bh = 2 * cell + 16
    sh = Image.new('RGB', (cols * cell, len(chunk) * bh), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for r, slug in enumerate(chunk):
        v = H[slug]; pool = {p['photo_id']: p for p in v['pool']}; y0 = r * bh
        d.text((3, y0 + 1), f'{slug} | {v["common"]} ({v["sci"]})', fill=(255, 255, 0), font=F)
        for k, pid in enumerate(v['candidates'][:12]):
            p = pool[pid]; x = (k % cols) * cell; y = y0 + 16 + (k // cols) * cell
            try:
                im = Image.open(f'{W}/dl/{slug}/{pid}.jpg').convert('RGB'); im.thumbnail((cell - 3, cell - 3))
                sh.paste(im, (x + (cell - im.width) // 2, y + (cell - im.height) // 2))
            except Exception: pass
            lab = f'{k + 1}{"N" if p["near_site"] else p["scope"][0]}'
            d.rectangle([x, y, x + 8 * len(lab) + 3, y + 14], fill=(0, 0, 0)); d.text((x + 2, y), lab, fill=(255, 255, 0), font=F)
    out = f'{W}/sheets/raw-{s0 // per + 1:02d}.jpg'; sh.save(out, quality=78); print(out, sh.size, chunk)
