"""Contact sheets of downloaded Commons site photos: 12 per sheet (4 x 3), labelled with a running number, topic and title.
Only photos not yet on a sheet are added. Numbers are stable (order of commons/dl.json)."""
import json, os
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/plitvice-lakes/work/'
dl = json.load(open(W + 'commons/dl.json'))
SJ = W + 'commons/sheeted.json'
sheeted = json.load(open(SJ)) if os.path.exists(SJ) else {}
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13); fontb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
except Exception: font = fontb = ImageFont.load_default()
C = 384; LAB = 34
items = [(i + 1, t, r) for i, (t, r) in enumerate(dl.items()) if r.get('ok')]
new = [x for x in items if x[1] not in sheeted]
n = len(set(sheeted.values()))
for k in range(0, len(new), 12):
    grp = new[k:k + 12]
    sh = Image.new('RGB', (C * 4, (C + LAB) * ((len(grp) + 3) // 4)), (30, 30, 30)); d = ImageDraw.Draw(sh)
    for j, (num, t, r) in enumerate(grp):
        x = (j % 4) * C; y = (j // 4) * (C + LAB)
        im = Image.open(W + 'commons/' + r['img']).convert('RGB'); im.thumbnail((C - 6, C - 6))
        sh.paste(im, (x + (C - im.width) // 2, y + (C - im.height) // 2))
        d.text((x + 4, y + C), f"#{num} {r['topic']}", fill=(255, 220, 120), font=fontb)
        d.text((x + 4, y + C + 16), t[:56], fill=(255, 255, 255), font=font)
    n += 1; fn = f'sheets/site-{n:02d}.jpg'; sh.save(W + fn, quality=85)
    for num, t, r in grp: sheeted[t] = fn
    print(fn, [g[0] for g in grp])
json.dump(sheeted, open(SJ, 'w'), indent=1, ensure_ascii=False)
