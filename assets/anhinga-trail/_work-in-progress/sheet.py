import os
from PIL import Image, ImageDraw, ImageFont
try: FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
except Exception: FONT = ImageFont.load_default()
def make_sheet(items, out, cols=6, cw=250, ch=200, bg=(96, 118, 138), title=None):
    """items: list of (label, path) ; RGBA images are composited on bg."""
    rows = (len(items) + cols - 1) // cols; top = 26 if title else 0
    sh = Image.new('RGB', (cols * cw, top + rows * (ch + 20)), (30, 30, 30)); d = ImageDraw.Draw(sh)
    if title: d.text((6, 4), title, fill=(255, 255, 120), font=FONT)
    for i, (label, path) in enumerate(items):
        x = (i % cols) * cw; y = top + (i // cols) * (ch + 20)
        cell = Image.new('RGB', (cw - 4, ch), bg)
        try:
            im = Image.open(path); im.load()
            if im.mode != 'RGBA': im = im.convert('RGBA')
            im.thumbnail((cw - 8, ch - 4))
            cell.paste(im, ((cw - 4 - im.width) // 2, (ch - im.height) // 2), im)
        except Exception as e:
            ImageDraw.Draw(cell).text((4, 4), 'ERR ' + repr(e)[:30], fill=(255, 0, 0), font=FONT)
        sh.paste(cell, (x + 2, y + 20)); d.text((x + 4, y + 2), label[:30], fill=(255, 255, 255), font=FONT)
    os.makedirs(os.path.dirname(out), exist_ok=True); sh.save(out, quality=82)
    return sh.size
