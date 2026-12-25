"""Contact sheets of downloaded reference-photo candidates (uncut). Usage: refsheet.py <prefix> <per_sheet> slug [slug ...] | plants | animals
Each row: one species, its candidates in download order, numbered. Records cell -> photo id in ref_index.json."""
import sys, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from PIL import Image, ImageDraw, ImageFont
prefix = sys.argv[1]; PER = int(sys.argv[2]); sel = sys.argv[3:]
D = load('downloads.json', {}); H = load('harvest.json', {})
REFSEL = load('ref_candidates.json', {})   # optional: explicit candidate photo ids per slug
T = 150; LAB = 14; COLS = int(os.environ.get('COLS', 7))
font = ImageFont.load_default(); idx = load('ref_index.json', {})
rows = []
for s in species():
    if not (s['slug'] in sel or ('plants' in sel and not is_animal(s)) or ('animals' in sel and is_animal(s))): continue
    ids = REFSEL.get(s['slug']) or [r['photo_id'] for r in D.get(s['slug'], [])]
    rows.append((s, ids[:COLS]))
for n in range(0, len(rows), PER):
    chunk = rows[n:n + PER]
    im = Image.new('RGB', (COLS * T, len(chunk) * (T + LAB)), (30, 30, 30)); d = ImageDraw.Draw(im)
    for r, (s, ids) in enumerate(chunk):
        y = r * (T + LAB)
        d.text((4, y + 1), f"{s['slug']} ({s['sci']})", fill=(255, 255, 120), font=font)
        idx[s['slug']] = ids
        files = {r_['photo_id']: r_['file'] for r_ in D.get(s['slug'], [])}
        meta = {c['photo_id']: c for c in H[s['slug']]['cands']}
        for k, pid in enumerate(ids):
            if pid not in files: continue
            ph = Image.open(WORK + files[pid]).convert('RGB'); ph.thumbnail((T - 4, T - 4))
            im.paste(ph, (k * T + (T - ph.width) // 2, y + LAB + (T - ph.height) // 2))
            c = meta.get(pid, {})
            d.text((k * T + 4, y + LAB + 2), f"{k + 1}" + ('' if c.get('near_site') else ' far' if not c.get('obscured') else ' obsc'), fill=(255, 255, 0), font=font)
    fn = WORK + f'sheets/{prefix}-{n // PER + 1:02d}.png'; im.save(fn); print(fn, [s['slug'] for s, _ in chunk])
save('ref_index.json', idx)
