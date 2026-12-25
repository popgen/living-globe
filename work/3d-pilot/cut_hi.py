# Cut one animal out of a photo at full resolution: python3 cut_hi.py <photo> <out.png> [max_side]
import sys, io, numpy as np
sys.path.insert(0, '/home/claude/packkit')
import ratelimit
from PIL import Image, ImageFilter
from scipy import ndimage
from rembg import remove, new_session
src, out = sys.argv[1], sys.argv[2]; max_side = int(sys.argv[3]) if len(sys.argv) > 3 else 1100
im = Image.open(src).convert('RGB')
with ratelimit.heavy_cpu():
    ses = new_session('isnet-general-use')
    small = im.copy(); small.thumbnail((900, 900))
    a = np.array(remove(small, session=ses, only_mask=True))
    lab, n = ndimage.label(a > 128)
    big = 1 + int(np.argmax(ndimage.sum(a > 128, lab, range(1, n + 1))))
    ys, xs = np.where(lab == big); k = im.width / small.width
    x0, x1, y0, y1 = xs.min() * k, xs.max() * k, ys.min() * k, ys.max() * k
    mx, my = (x1 - x0) * .12, (y1 - y0) * .12
    box = (int(max(0, x0 - mx)), int(max(0, y0 - my)), int(min(im.width, x1 + mx)), int(min(im.height, y1 + my)))
    crop = im.crop(box); crop.thumbnail((max_side * 1.3, max_side * 1.3))
    m = np.array(remove(crop, session=ses, only_mask=True))
lab, n = ndimage.label(m > 100)
big = 1 + int(np.argmax(ndimage.sum(m > 100, lab, range(1, n + 1))))
m = np.where(lab == big, m, 0).astype(np.uint8)
m = np.array(Image.fromarray(m).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)))
rgba = np.dstack([np.array(crop), m]); ys, xs = np.where(m > 20)
res = Image.fromarray(rgba, 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
res.save(out); print(out, res.size, 'from', im.size, 'box', box)
