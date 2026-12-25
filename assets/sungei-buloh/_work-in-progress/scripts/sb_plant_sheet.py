"""Contact sheets for plants and fungi: 8 candidate photos per species, 4 species per sheet."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/sungei-buloh/work/'
picks = json.load(open(W + 'data/picks.json')); h = json.load(open(W + 'data/harvest.json'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
BW, BH = 190, 150
slugs = [s for s in h if not h[s]['folder'].startswith('wildlife') and s in picks]
for k in range(0, len(slugs), 4):
    grp = slugs[k:k + 4]
    S = Image.new('RGB', (8 * BW, len(grp) * (BH + 20)), (30, 30, 30)); d = ImageDraw.Draw(S)
    for r, s in enumerate(grp):
        y = r * (BH + 20)
        d.text((4, y + 2), f'{s} ({h[s]["sci"]})', fill=(255, 255, 0), font=F)
        for i, p in enumerate(picks[s][:8]):
            try:
                t = Image.open(p['local']).convert('RGB'); t.thumbnail((BW - 4, BH - 2)); S.paste(t, (i * BW + (BW - t.width) // 2, y + 18 + (BH - t.height) // 2))
            except Exception: pass
            d.text((i * BW + 4, y + 20), f'#{i + 1}{"" if p["near_site"] else p["scope"][0].upper()}', fill=(255, 255, 255), font=F, stroke_width=2, stroke_fill=(0, 0, 0))
    fn = W + f'sheets/plants-{k // 4 + 1}.jpg'; S.save(fn, quality=80); print(fn, grp)
