#!/usr/bin/env python3
"""Sheets of raw candidate photos (not cutouts), N species per image. Usage: ref_sheet.py out-prefix per_image slug slug ..."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/boulders-beach/work'
H = json.load(open(W + '/state/harvest.json'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
pre = sys.argv[1]; per = int(sys.argv[2]); slugs = sys.argv[3:]; cell = 256; cols = 6
for s in range(0, len(slugs), per):
    chunk = slugs[s:s + per]
    sh = Image.new('RGB', (cols * cell, len(chunk) * (cell + 20)), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for r, slug in enumerate(chunk):
        v = H[slug]; pool = {p['photo_id']: p for p in v['pool']}
        d.text((4, r * (cell + 20) + 2), f'{slug}  {v["common"]} ({v["sci"]})', fill=(255, 255, 0), font=F)
        for k, pid in enumerate(v['candidates'][:cols]):
            p = pool[pid]
            try:
                im = Image.open(f'{W}/dl/{slug}/{pid}.jpg').convert('RGB'); im.thumbnail((cell - 4, cell - 4))
                sh.paste(im, (k * cell + (cell - im.width) // 2, r * (cell + 20) + 20 + (cell - im.height) // 2))
            except Exception as e: pass
            x, y = k * cell + 3, r * (cell + 20) + 22
            lab = f'{k + 1} {"N" if p["near_site"] else p["scope"][0]}'
            d.rectangle([x - 1, y, x + 34, y + 16], fill=(0, 0, 0)); d.text((x, y), lab, fill=(255, 255, 0), font=F)
    out = f'{W}/sheets/{pre}-{s // per + 1}.jpg'; sh.save(out, quality=80); print(out, sh.size)
