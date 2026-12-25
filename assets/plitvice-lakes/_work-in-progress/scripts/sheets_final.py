"""Final check sheets of the cutouts actually written to the pack (after resizing and any full-resolution re-masking).
6 per row, 256 px cells on magenta; label = species, pose/faces, size, HR if re-masked from the original. Usage: sheets_final.py [slug ...]"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
SITE = '/home/claude/packs/plitvice-lakes/'; W = SITE + 'work/'; PACK = SITE + 'pack/'
A = json.load(open(W + 'data/species_assets.json'))['assets']
cuts = [a for a in A if a['kind'] == 'cutout' and (len(sys.argv) < 2 or a['file'].split('/')[2] in sys.argv[1:])]
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
except Exception: font = ImageFont.load_default()
C = 256; LAB = 32; COLS = 6; PER = 24
for k in range(0, len(cuts), PER):
    grp = cuts[k:k + PER]; rows = (len(grp) + COLS - 1) // COLS
    sh = Image.new('RGB', (C * COLS, rows * (C + LAB)), (30, 30, 30)); d = ImageDraw.Draw(sh)
    for j, a in enumerate(grp):
        x = (j % COLS) * C; y = (j // COLS) * (C + LAB)
        cell = Image.new('RGB', (C, C), (205, 70, 200)); c = Image.open(PACK + a['file']).convert('RGBA'); c.thumbnail((C - 8, C - 8))
        cell.paste(c, ((C - c.width) // 2, (C - c.height) // 2), c); sh.paste(cell, (x, y)); d.rectangle((x, y, x + C - 1, y + C - 1), outline=(30, 30, 30))
        d.text((x + 3, y + C + 1), a['file'].split('/')[2][:34], fill=(255, 220, 120), font=font)
        d.text((x + 3, y + C + 15), f"{a['pose']} / {a['faces']}  {a['width']}x{a['height']}" + ('  HR' if 'full-resolution' in a['modifications'] else ''), fill=(255, 255, 255), font=font)
    fn = f'sheets/final-{k // PER + 1:02d}.jpg'; sh.save(W + fn, quality=86); print(fn, len(grp))
