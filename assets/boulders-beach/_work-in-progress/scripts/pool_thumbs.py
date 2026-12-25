#!/usr/bin/env python3
"""Small thumbnails of the non-candidate pool of a species, as a numbered overview sheet. Usage: pool_thumbs.py slug [cell] [cols]"""
import sys, json, os, io
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_photo
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/boulders-beach/work'; slug = sys.argv[1]; cell = int(sys.argv[2]) if len(sys.argv) > 2 else 120; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 13
H = json.load(open(W + '/state/harvest.json')); v = H[slug]; cand = set(v['candidates'])
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
os.makedirs(f'{W}/dl_small/{slug}', exist_ok=True)
items = [(i, p) for i, p in enumerate(v['pool']) if p['photo_id'] not in cand]
per = cols * 9; n = 0
for s in range(0, len(items), per):
    chunk = items[s:s + per]; rows = (len(chunk) + cols - 1) // cols
    sh = Image.new('RGB', (cols * cell, rows * cell), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for k, (i, p) in enumerate(chunk):
        fn = f'{W}/dl_small/{slug}/{p["photo_id"]}.jpg'
        try:
            if not os.path.exists(fn): open(fn, 'wb').write(inat_photo(p['url_square'].replace('/square.', '/small.')))
            im = Image.open(fn).convert('RGB'); im.thumbnail((cell - 2, cell - 2))
            sh.paste(im, ((k % cols) * cell + (cell - im.width) // 2, (k // cols) * cell + (cell - im.height) // 2))
        except Exception as e: pass
        x, y = (k % cols) * cell + 2, (k // cols) * cell + 1
        d.rectangle([x - 1, y, x + 30, y + 14], fill=(0, 0, 0)); d.text((x, y), str(i), fill=(255, 255, 0), font=F)
    n += 1; out = f'{W}/sheets/pool-{slug}-{n}.jpg'; sh.save(out, quality=80); print(out, sh.size)
