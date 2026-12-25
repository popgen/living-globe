#!/usr/bin/env python3
"""Contact sheets of downloaded Commons site photos. Usage: site_sheet.py [start_index]  (numbers are positions in commons/site.json among ok files)"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
W = '/home/claude/packs/boulders-beach/work'
st = json.load(open(W + '/commons/site.json')); ok = [(t, r) for t, r in st.items() if r.get('ok')]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
start = int(sys.argv[1]) if len(sys.argv) > 1 else 0; cols, cw, ch, per = 4, 384, 270, 16
n = 0
for s in range(start, len(ok), per):
    chunk = ok[s:s + per]; rows = (len(chunk) + cols - 1) // cols
    sh = Image.new('RGB', (cols * cw, rows * (ch + 34)), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for k, (t, r) in enumerate(chunk):
        im = Image.open(r['img']).convert('RGB'); im.thumbnail((cw - 4, ch - 2))
        x, y = (k % cols) * cw, (k // cols) * (ch + 34)
        sh.paste(im, (x + (cw - im.width) // 2, y + 34 + (ch - im.height) // 2))
        d.text((x + 3, y + 1), f'{s + k} [{r["topic"]}]', fill=(255, 255, 0), font=F); d.text((x + 3, y + 17), t[:46], fill=(255, 255, 255), font=F)
    out = f'{W}/sheets/site-{s:03d}.jpg'; sh.save(out, quality=80); print(out, sh.size, len(chunk))
