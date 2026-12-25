"""Contact sheets of downloaded Commons photos, numbered; index written to data/site_index.json. Usage: zealandia_sitesheet.py [start]"""
import sys, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from PIL import Image, ImageDraw, ImageFont
d = load('commons.json', {}); T = 236; COLS = 6; LAB = 26; PER = 30
start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
items = [(t, r) for t, r in d.items() if r.get('img') and os.path.exists(WORK + r['img'])]
save('site_index.json', [t for t, _ in items])
font = ImageFont.load_default()
for n in range(start, len(items), PER):
    chunk = items[n:n + PER]; rows = (len(chunk) + COLS - 1) // COLS
    im = Image.new('RGB', (COLS * T, rows * (T + LAB)), (30, 30, 30)); dr = ImageDraw.Draw(im)
    for k, (t, r) in enumerate(chunk):
        x = (k % COLS) * T; y = (k // COLS) * (T + LAB)
        ph = Image.open(WORK + r['img']).convert('RGB'); ph.thumbnail((T - 4, T - 4))
        im.paste(ph, (x + (T - ph.width) // 2, y + LAB + (T - ph.height) // 2))
        dr.text((x + 3, y + 1), f"{n + k + 1} {t[:36]}", fill=(255, 255, 120), font=font)
        dr.text((x + 3, y + 12), f"{t[36:74]}", fill=(200, 200, 200), font=font)
    fn = WORK + f'sheets/site-{n // PER + 1:02d}.png'; im.save(fn); print(fn, len(chunk))
