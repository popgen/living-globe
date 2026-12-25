"""Screening sheets: the 14 candidate PHOTOS of each animal species not yet cut, 2 species per sheet, to choose which to send to background removal."""
import json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/plitvice-lakes/work/'
h = json.load(open(W + 'data/harvest.json')); cut = json.load(open(W + 'data/cut.json'))
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13); fontb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
except Exception: font = fontb = ImageFont.load_default()
C = 224; COLS = 7; LAB = 18; HEAD = 26
def block(slug):
    v = h[slug]; cands = v['candidates']; rows = (len(cands) + COLS - 1) // COLS or 1
    im = Image.new('RGB', (C * COLS, HEAD + rows * (C + LAB)), (30, 30, 30)); d = ImageDraw.Draw(im)
    d.text((6, 4), f"{slug}  |  {v['common']} ({v['sci']})", fill=(255, 255, 255), font=fontb)
    for i, r in enumerate(cands):
        x = (i % COLS) * C; y = HEAD + (i // COLS) * (C + LAB)
        c = Image.open(W + r['large_file']).convert('RGB'); c.thumbnail((C - 6, C - 6)); im.paste(c, (x + (C - c.width) // 2, y + (C - c.height) // 2))
        d.text((x + 4, y + C + 1), f"#{i + 1} {r['scope'][0]} {r['lw']}x{r['lh']}", fill=(255, 255, 255), font=font)
    return im
todo = [s for s, v in h.items() if v['folder'].startswith('wildlife') and len(cut.get(s, {})) < 12]
for i in range(0, len(todo), 2):
    pair = todo[i:i + 2]; bl = [block(s) for s in pair]
    sh = Image.new('RGB', (C * COLS, sum(b.height for b in bl)), (30, 30, 30)); y = 0
    for b in bl: sh.paste(b, (0, y)); y += b.height
    fn = f'sheets/screen-{i // 2 + 1:02d}.jpg'; sh.save(W + fn, quality=84); print(fn, pair)
