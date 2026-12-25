"""Contact sheets of downloaded Commons images, 20 per sheet, numbered in download order."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/sungei-buloh/work/'
d0 = json.load(open(W + 'data/commons.json'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
items = [r for r in d0.values() if r.get('local')]
start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
idxp = W + 'data/commons_index.json'
idx = json.load(open(idxp)) if os.path.exists(idxp) else []
for r in items:
    if r['title'] not in idx: idx.append(r['title'])
json.dump(idx, open(idxp, 'w'), indent=0, ensure_ascii=False)
BW, BH, COLS = 304, 228, 5
for k in range(start, len(idx), 20):
    grp = idx[k:k + 20]; rows = (len(grp) + COLS - 1) // COLS
    S = Image.new('RGB', (COLS * BW, rows * (BH + 30)), (30, 30, 30)); d = ImageDraw.Draw(S)
    for i, t in enumerate(grp):
        r = d0[t]; x, y = (i % COLS) * BW, (i // COLS) * (BH + 30)
        im = Image.open(r['local']).convert('RGB'); im.thumbnail((BW - 4, BH)); S.paste(im, (x + (BW - im.width) // 2, y + 30 + (BH - im.height) // 2))
        d.text((x + 3, y + 1), f'[{k + i}] {t[:38]}', fill=(255, 255, 0), font=F)
        d.text((x + 3, y + 15), f'{(r.get("license") or "")[:14]} | {(r.get("commons_description") or "")[:28]}', fill=(200, 200, 200), font=F)
    fn = W + f'sheets/commons-{k // 20 + 1}.jpg'; S.save(fn, quality=80); print(fn, len(grp))
