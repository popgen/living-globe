"""Contact sheets of cutout candidates: up to 12 per species (2 rows of 6), each labelled with its index.
Usage: sheets.py <prefix> slug [slug ...]   -> work/sheets/<prefix>-NN.png and work/data/sheet_index.json (cell number -> photo id)."""
import sys, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from PIL import Image, ImageDraw, ImageFont

T = 176; COLS = 6; LAB = 16; PER = 4
BG = [(96, 96, 104), (58, 92, 68)]
C = load('cuts.json', {})
prefix = sys.argv[1]; only = sys.argv[2:]
font = ImageFont.load_default()
rows = []
for s in species():
    if not is_animal(s) or s['slug'] not in only: continue
    cs = [v for v in C.values() if v.get('slug') == s['slug'] and v.get('ok')]
    if os.environ.get('PASS1'):
        p2 = {r['photo_id'] for r in load('downloads.json')[s['slug']] if r.get('pass') == 2}
        cs = [v for v in cs if v['photo_id'] not in p2]
    if os.environ.get('PASS2'):
        p2 = {r['photo_id'] for r in load('downloads.json')[s['slug']] if r.get('pass') == 2}
        cs = [v for v in cs if v['photo_id'] in p2]
    # tiny or border-touching ones last
    cs.sort(key=lambda r: (max(r['w'], r['h']) < 140, -r['score']))
    sk = int(os.environ.get('SKIP', 0))
    rows.append((s, cs[sk:sk + 12], len(cs)))
idx = load('sheet_index.json', {})
os.makedirs(WORK + 'sheets', exist_ok=True)
for n in range(0, len(rows), PER):
    chunk = rows[n:n + PER]
    hts = [LAB + T * (1 if len(cs) <= COLS else 2) for _, cs, _ in chunk]
    im = Image.new('RGB', (COLS * T, sum(hts)), (30, 30, 30)); d = ImageDraw.Draw(im)
    y = 0
    for (s, cs, tot), ht in zip(chunk, hts):
        d.text((4, y + 2), f"{s['slug']}  ({s['sci']})  {tot} usable", fill=(255, 255, 120), font=font)
        idx[s['slug']] = [c['photo_id'] for c in cs]
        for k, c in enumerate(cs):
            x = (k % COLS) * T; yy = y + LAB + (k // COLS) * T
            d.rectangle([x + 1, yy + 1, x + T - 2, yy + T - 2], fill=BG[(k + k // COLS) % 2])
            cu = Image.open(WORK + c['png']).convert('RGBA'); cu.thumbnail((T - 8, T - 8))
            im.paste(cu, (x + (T - cu.width) // 2, yy + (T - cu.height) // 2), cu)
            d.text((x + 4, yy + 3), f"{k + 1}  {c['w']}x{c['h']}" + (f" T{c['touch']}" if c['touch'] else ''), fill=(255, 255, 255), font=font)
        y += ht
    fn = WORK + f'sheets/{prefix}-{n // PER + 1:02d}.png'; im.save(fn)
    print(fn, [s['slug'] for s, _, _ in chunk])
save('sheet_index.json', idx)
