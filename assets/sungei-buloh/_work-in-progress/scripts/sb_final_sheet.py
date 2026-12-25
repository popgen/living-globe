"""Verification sheets of the final cutouts, 12 per sheet, on two backgrounds. Args: slugs or nothing for all."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/sungei-buloh/work/'
final = json.load(open(W + 'data/final.json'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
only = sys.argv[2:]; tag = sys.argv[1] if len(sys.argv) > 1 else 'all'
items = [(s, r) for s in final for r in final[s] if r.get('file') and (not only or s in only)]
BW, BH, COLS = 380, 300, 4
for k in range(0, len(items), 12):
    grp = items[k:k + 12]; rows = (len(grp) + COLS - 1) // COLS
    S = Image.new('RGB', (COLS * BW, rows * (BH + 18)), (30, 30, 30)); d = ImageDraw.Draw(S)
    for i, (s, r) in enumerate(grp):
        x, y = (i % COLS) * BW, (i // COLS) * (BH + 18)
        box = Image.new('RGB', (BW - 4, BH), (200, 70, 200) if (i + i // COLS) % 2 == 0 else (70, 130, 90))
        c = Image.open(r['file']).convert('RGBA'); c.thumbnail((BW - 16, BH - 12)); box.paste(c, ((BW - 4 - c.width) // 2, (BH - c.height) // 2), c)
        S.paste(box, (x + 2, y + 18))
        d.text((x + 4, y + 2), f'{s[:26]} | {r["pose"]} | {r["faces"]} | {r["w"]}x{r["h"]}{"" if "recut" in (r.get("method") or "") else " *"}', fill=(255, 255, 255), font=F)
    fn = W + f'sheets/final-{tag}-{k // 12 + 1}.jpg'; S.save(fn, quality=82); print(fn)
