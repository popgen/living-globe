#!/usr/bin/env python3
"""Site-context photos taken from the openly licensed iNaturalist penguin observations at the site. Usage: inat_site.py idx idx ...  (pool indexes); builds sheets/inat-site-N.jpg"""
import sys, json, os
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_photo
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/boulders-beach/work'; slug = 'african-penguin'
v = json.load(open(W + '/state/harvest.json'))[slug]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
idxs = [int(a) for a in sys.argv[1:]]; cols, cw, ch, per = 4, 384, 270, 16
for i in idxs:
    p = v['pool'][i]; fn = f'{W}/inat_site/{p["photo_id"]}.jpg'
    if not os.path.exists(fn):
        try: open(fn, 'wb').write(inat_photo(p['url_square'].replace('/square.', '/large.')))
        except Exception as e: print('fail', i, repr(e)[:80])
for s in range(0, len(idxs), per):
    chunk = idxs[s:s + per]; rows = (len(chunk) + cols - 1) // cols
    sh = Image.new('RGB', (cols * cw, rows * (ch + 20)), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for k, i in enumerate(chunk):
        p = v['pool'][i]
        try:
            im = Image.open(f'{W}/inat_site/{p["photo_id"]}.jpg').convert('RGB'); im.thumbnail((cw - 4, ch - 2))
            x, y = (k % cols) * cw, (k // cols) * (ch + 20); sh.paste(im, (x + (cw - im.width) // 2, y + 20 + (ch - im.height) // 2))
            d.text((x + 3, y + 2), f'p{i} {p["license"]} {p["observed_on"]} {p["km_from_site"]}km', fill=(255, 255, 0), font=F)
        except Exception as e: pass
    out = f'{W}/sheets/inat-site-{s // per + 1}.jpg'; sh.save(out, quality=80); print(out, sh.size)
