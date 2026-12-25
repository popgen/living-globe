"""Verification sheets of the chosen cutouts at larger size, labelled slug / pose / faces. Usage: zealandia_verify.py [slug ...] (default: all picks)"""
import sys, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from PIL import Image, ImageDraw, ImageFont
P = load('picks.json', {}); C = load('cuts.json', {}); only = sys.argv[1:]
T = 290; COLS = 5; LAB = 24; PER = 20; font = ImageFont.load_default()
items = [(s['slug'], p) for s in species() for p in P.get(s['slug'], []) if not only or s['slug'] in only]
for n in range(0, len(items), PER):
    chunk = items[n:n + PER]; rows = (len(chunk) + COLS - 1) // COLS
    im = Image.new('RGB', (COLS * T, rows * (T + LAB)), (30, 30, 30)); d = ImageDraw.Draw(im)
    for k, (slug, p) in enumerate(chunk):
        x = (k % COLS) * T; y = (k // COLS) * (T + LAB)
        d.rectangle([x + 1, y + LAB, x + T - 2, y + LAB + T - 2], fill=[(150, 150, 158), (70, 110, 84)][(k + k // COLS) % 2])
        c = C[f"{slug}/{p['photo_id']}"]; cu = Image.open(WORK + c['png']).convert('RGBA'); cu.thumbnail((T - 10, T - 10))
        im.paste(cu, (x + (T - cu.width) // 2, y + LAB + (T - cu.height) // 2), cu)
        d.text((x + 4, y + 1), f"{slug[:30]}", fill=(255, 255, 120), font=font)
        d.text((x + 4, y + 12), f"{p['pose']} / faces {p['faces']}  {c['w']}x{c['h']}", fill=(255, 255, 255), font=font)
    fn = WORK + f"sheets/verify-{'x' if only else ''}{n // PER + 1:02d}.png"; im.save(fn); print(fn, len(chunk))
