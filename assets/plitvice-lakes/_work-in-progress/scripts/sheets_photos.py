"""Contact sheets of candidate PHOTOS (not cutouts). 4 species per sheet, 8 thumbs each.
Usage: sheets_photos.py plants   -> every non-animal species, all candidates
       sheets_photos.py refs     -> the chosen reference photos of every species (from data/picks.json), 8 species per sheet"""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/plitvice-lakes/work/'
h = json.load(open(W + 'data/harvest.json'))
mode = sys.argv[1]
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13); fontb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except Exception: font = fontb = ImageFont.load_default()
def row(slug, items, C, COLS):
    v = h[slug]
    im = Image.new('RGB', (C * COLS, 24 + C + 16), (30, 30, 30)); d = ImageDraw.Draw(im)
    d.text((6, 3), f"{slug} | {v['common']} ({v['sci']}) | local open obs {v.get('local_open_licence_obs')}", fill=(255, 255, 255), font=fontb)
    for i, (n, r) in enumerate(items[:COLS]):
        c = Image.open(W + r['large_file']).convert('RGB'); c.thumbnail((C - 6, C - 6))
        im.paste(c, (i * C + (C - c.width) // 2, 24 + (C - c.height) // 2))
        d.text((i * C + 4, 24 + C + 1), f"#{n} {r['scope'][0]} {r['lw']}x{r['lh']} f{r.get('faves', 0)}", fill=(255, 255, 255), font=font)
    return im
if mode == 'plants':
    sl = [s for s, v in h.items() if not v['folder'].startswith('wildlife')]; C, COLS, PER = 196, 8, 4
    blocks = [row(s, list(enumerate(h[s]['candidates'], 1)), C, COLS) for s in sl]; pre = 'plants'
else:
    picks = json.load(open(W + 'data/picks.json')); C, COLS, PER = 196, 4, 8
    sl = [s for s in h if s in picks]
    blocks = [row(s, [(n, h[s]['candidates'][n - 1]) for n in picks[s]['refs']], C, COLS) for s in sl]; pre = 'refs'
if mode == 'plants':
    for i in range(0, len(blocks), PER):
        bl = blocks[i:i + PER]; sh = Image.new('RGB', (C * COLS, sum(b.height for b in bl)), (30, 30, 30)); y = 0
        for b in bl: sh.paste(b, (0, y)); y += b.height
        fn = f'sheets/{pre}-{i // PER + 1:02d}.jpg'; sh.save(W + fn, quality=85); print(fn, sl[i:i + PER])
else:
    # two columns of four species
    for i in range(0, len(blocks), PER):
        bl = blocks[i:i + PER]; hh = max(b.height for b in bl)
        sh = Image.new('RGB', (C * COLS * 2, hh * 4), (30, 30, 30))
        for k, b in enumerate(bl): sh.paste(b, ((k % 2) * C * COLS, (k // 2) * hh))
        fn = f'sheets/{pre}-{i // PER + 1:02d}.jpg'; sh.save(W + fn, quality=85); print(fn, sl[i:i + PER])
