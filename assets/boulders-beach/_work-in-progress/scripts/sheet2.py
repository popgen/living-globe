#!/usr/bin/env python3
"""Two (or more) species per image. Usage: sheet2.py out-name slug1 slug2 ...  (12 cands each, 6 cols)"""
import sys
sys.path.insert(0, '/home/claude/packs/boulders-beach/work/scripts')
from PIL import Image
import sheet
out = sys.argv[1]; ims = []
for s in sys.argv[2:]:
    var = None
    if s.endswith(':group'): s, var = s[:-6], 'group'
    for fn in sheet.sheets(s, 6, 256, 12, var): ims.append(Image.open(fn))
W = max(i.width for i in ims); H = sum(i.height for i in ims)
sh = Image.new('RGB', (W, H)); y = 0
for i in ims: sh.paste(i, (0, y)); y += i.height
fn = f'/home/claude/packs/boulders-beach/work/sheets/{out}.jpg'; sh.save(fn, quality=80); print(fn, sh.size)
