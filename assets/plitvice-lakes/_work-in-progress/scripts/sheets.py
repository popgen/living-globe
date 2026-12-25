"""Contact sheets of cutout candidates: 2 species per sheet, 7 x 2 cells each, on a flat magenta ground so halos show.
Usage: sheets.py            -> build sheets for every species that has cut results and no sheet yet
Cell label: #index scope(n/r/w) t<edges touched> WxH of the cutout. Failed cutouts show the original photo with a red label."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/plitvice-lakes/work/'
h = json.load(open(W + 'data/harvest.json')); cut = json.load(open(W + 'data/cut.json'))
SJ = W + 'data/sheets.json'
sheets = json.load(open(SJ)) if os.path.exists(SJ) else {}
C = 224; COLS = 7; LAB = 18; HEAD = 26
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13); fontb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
except Exception: font = fontb = ImageFont.load_default()
BG = (205, 70, 200)

def block(slug):
    v = h[slug]; cands = v['candidates']; rows = (len(cands) + COLS - 1) // COLS or 1
    im = Image.new('RGB', (C * COLS, HEAD + rows * (C + LAB)), (30, 30, 30)); d = ImageDraw.Draw(im)
    d.text((6, 4), f"{slug}  |  {v['common']} ({v['sci']})  |  local open-licence obs {v.get('local_open_licence_obs')}", fill=(255, 255, 255), font=fontb)
    for i, r in enumerate(cands):
        x = (i % COLS) * C; y = HEAD + (i // COLS) * (C + LAB)
        rec = cut.get(slug, {}).get(str(r['photo_id']))
        cell = Image.new('RGB', (C, C), BG)
        if rec and rec.get('ok'):
            c = Image.open(W + rec['png']).convert('RGBA'); c.thumbnail((C - 8, C - 8))
            cell.paste(c, ((C - c.width) // 2, (C - c.height) // 2), c)
            lab = f"#{i + 1} {r['scope'][0]} t{rec['touch']} {rec['w']}x{rec['h']}"; col = (255, 255, 255)
        else:
            c = Image.open(W + r['large_file']).convert('RGB'); c.thumbnail((C - 8, C - 8)); cell.paste(c, ((C - c.width) // 2, (C - c.height) // 2))
            lab = f"#{i + 1} {r['scope'][0]} NO CUT (photo)"; col = (255, 120, 120)
        im.paste(cell, (x, y)); d.text((x + 4, y + C + 1), lab, fill=col, font=font)
        d.rectangle((x, y, x + C - 1, y + C - 1), outline=(30, 30, 30))
    return im

sel = json.load(open(W + 'data/cut_select.json')) if os.path.exists(W + 'data/cut_select.json') else {}
def is_ready(s, v):
    if s in sel: return all(str(v['candidates'][n - 1]['photo_id']) in cut.get(s, {}) for n in sel[s])
    return len(cut.get(s, {})) >= 12
ready = [s for s, v in h.items() if v['folder'].startswith('wildlife') and s not in sheets and v['candidates'] and is_ready(s, v)]
n = len(set(sheets.values()))
for i in range(0, len(ready), 2):
    pair = ready[i:i + 2]
    if len(pair) < 2 and not os.path.exists(W + 'data/cut.DONE') and '--all' not in sys.argv: break
    bl = [block(s) for s in pair]
    sh = Image.new('RGB', (C * COLS, sum(b.height for b in bl)), (30, 30, 30)); y = 0
    for b in bl: sh.paste(b, (0, y)); y += b.height
    n += 1; fn = f'sheets/cut-{n:02d}.jpg'; sh.save(W + fn, quality=85)
    for s in pair: sheets[s] = fn
    print(fn, pair)
json.dump(sheets, open(SJ, 'w'), indent=1)
