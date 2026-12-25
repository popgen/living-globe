#!/usr/bin/env python3
"""Larger view of chosen cutouts for verification. Usage: final_sheet.py out cell cols slug:ref[g],ref,... [slug:...]   or   final_sheet.py out cell cols @picks slug slug ... (uses picks.CUTOUTS)"""
import sys, json, os
sys.path.insert(0, '/home/claude/packs/boulders-beach/work/scripts')
from PIL import Image, ImageDraw, ImageFont
W = '/home/claude/packs/boulders-beach/work'
H = json.load(open(W + '/state/harvest.json')); C = json.load(open(W + '/state/cutouts.json'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
out, cell, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); items = []
def res(slug, ref):
    v = H[slug]
    return v['pool'][int(ref[1:])]['photo_id'] if str(ref).startswith('e') else v['candidates'][int(ref) - 1]
if sys.argv[4] == '@picks':
    import picks
    for slug in sys.argv[5:]:
        for ref, variant, pose, faces, note in picks.CUTOUTS.get(slug, []): items.append((slug, str(ref), variant == 'group', f'{pose}/{faces}'))
else:
    for a in sys.argv[4:]:
        slug, refs = a.split(':')
        for r in refs.split(','): items.append((slug, r.rstrip('g'), r.endswith('g'), ''))
per = cols * 3 if len(items) > cols * 3 else len(items); n = 0
for s in range(0, len(items), per):
    chunk = items[s:s + per]; rows = (len(chunk) + cols - 1) // cols
    sh = Image.new('RGB', (cols * cell, rows * (cell + 36)), (0, 0, 0)); d = ImageDraw.Draw(sh)
    for k, (slug, ref, grp, lab) in enumerate(chunk):
        pid = res(slug, ref); r = C.get(slug, {}).get(str(pid)); x, y = (k % cols) * cell, (k // cols) * (cell + 36)
        hi = f'{W}/cut/{slug}/{pid}-hi{"-group" if grp else ""}.png'
        png = hi if os.path.exists(hi) else (r and (r['group']['png'] if grp and r.get('group') else r.get('png')))
        d.text((x + 3, y + 1), f'{slug[:26]}', fill=(255, 255, 0), font=F)
        if not png: d.text((x + 3, y + 18), f'{ref} NOT CUT', fill=(255, 80, 80), font=F); continue
        im = Image.open(png).convert('RGBA'); w0, h0 = im.size; im.thumbnail((cell - 6, cell - 6))
        # two-tone background so both dark and light edges show
        tile = Image.new('RGB', (cell, cell), (205, 80, 200)); ImageDraw.Draw(tile).rectangle([0, cell // 2, cell, cell], fill=(70, 150, 90))
        tile.paste(im, ((cell - im.width) // 2, (cell - im.height) // 2), im); sh.paste(tile, (x, y + 36))
        d.text((x + 3, y + 18), f'{ref}{"g" if grp else ""} {w0}x{h0}{" HI" if png == hi else ""} {lab}', fill=(255, 255, 255), font=F)
    n += 1; fn = f'{W}/sheets/{out}-{n}.jpg'; sh.save(fn, quality=84); print(fn, sh.size)
