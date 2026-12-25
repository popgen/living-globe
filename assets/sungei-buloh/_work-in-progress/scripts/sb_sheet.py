"""Contact sheets: for each animal, every candidate photo beside its cutout, numbered. Args: slugs (default: all with cuts and no sheet yet)."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/sungei-buloh/work/'
picks = json.load(open(W + 'data/picks.json')); cuts = json.load(open(W + 'data/cuts.json')); h = json.load(open(W + 'data/harvest.json'))
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
except Exception: F = ImageFont.load_default()
BW, BH, COLS = 190, 150, 4
BG = (200, 70, 200)
def fit(im, w, h):
    im = im.copy(); im.thumbnail((w, h)); return im
def sheet(slug, start=0, count=12, suffix=''):
    ps = picks[slug][start:start + count]; cm = {r['photo_id']: r for r in cuts.get(slug, [])}
    rows = (len(ps) + COLS - 1) // COLS
    cw, ch = BW * 2 + 8, BH + 20
    S = Image.new('RGB', (COLS * cw, rows * ch + 20), (30, 30, 30)); d = ImageDraw.Draw(S)
    d.text((4, 2), f'{slug}  ({h[slug]["common"]})  candidates {start + 1}-{start + len(ps)}', fill=(255, 255, 0), font=F)
    for i, p in enumerate(ps):
        x, y = (i % COLS) * cw, 20 + (i // COLS) * ch
        try:
            t = fit(Image.open(p['local']).convert('RGB'), BW, BH); S.paste(t, (x + (BW - t.width) // 2, y + 18 + (BH - t.height) // 2))
        except Exception: pass
        r = cm.get(p['photo_id']) or {}
        box = Image.new('RGB', (BW, BH), BG)
        if r.get('png'):
            c = fit(Image.open(r['png']), BW - 6, BH - 6); box.paste(c, ((BW - c.width) // 2, (BH - c.height) // 2), c)
        S.paste(box, (x + BW + 2, y + 18))
        lab = f'#{start + i + 1} {"NRW"["near region world".split().index(p["scope"])] if not p["near_site"] else "N"} ' + (f't{r.get("touch")} {r.get("w")}x{r.get("h")}' if r.get('png') else 'no cut')
        d.text((x + 3, y + 2), lab, fill=(255, 255, 255), font=F)
    os.makedirs(W + 'sheets', exist_ok=True); fn = W + f'sheets/{slug}{suffix}.jpg'; S.save(fn, quality=80); return fn
if __name__ == '__main__':
    args = sys.argv[1:]
    slugs = args or [s for s in cuts if len(cuts[s]) >= len(picks[s])]
    for s in slugs:
        n = len(picks[s])
        for st in range(0, n, 12):
            suf = '' if st == 0 else f'-{st // 12 + 1}'
            if args or not os.path.exists(W + f'sheets/{s}{suf}.jpg'): print(sheet(s, st, 12, suf))
