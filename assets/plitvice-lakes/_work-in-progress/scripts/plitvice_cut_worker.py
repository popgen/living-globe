"""Worker: background removal for one batch, then exit so the model's memory is released. Called by cut.py while it holds the heavy_cpu lock.
argv[1] = path of a JSON list of [slug, large_file, photo_id]; writes results to argv[2]."""
import sys, json, os
import numpy as np
from PIL import Image
from rembg import remove, new_session
from scipy import ndimage
W = '/home/claude/packs/plitvice-lakes/work/'
jobs = json.load(open(sys.argv[1])); sess = new_session('isnet-general-use'); res = []

def process(slug, large_file, pid):
    im = Image.open(W + large_file).convert('RGB')
    out = remove(im, session=sess)
    arr = np.array(out); a = arr[:, :, 3] > 128
    frac = float(a.mean())
    rec = {'photo_id': pid, 'frac': round(frac, 3), 'ok': False}
    if frac < 0.008 or frac > 0.85: return rec
    H, Wd = a.shape
    rad = max(2, int(0.006 * max(H, Wd)))            # keep fragments close to the main object (legs, antennae, wing tips)
    dil = ndimage.binary_dilation(a, iterations=rad)
    lab, n = ndimage.label(dil)
    if n == 0: return rec
    sizes = ndimage.sum(a, lab, range(1, n + 1)); k = int(np.argmax(sizes)) + 1
    keep = (lab == k) & a
    ys, xs = np.where(keep)
    touch = int(sum([xs.min() <= 2, ys.min() <= 2, xs.max() >= Wd - 3, ys.max() >= H - 3]))
    main = float(sizes.max() / max(1, a.sum()))
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
    m = 4
    box = (max(0, xs.min() - m), max(0, ys.min() - m), min(Wd, xs.max() + 1 + m), min(H, ys.max() + 1 + m))
    c = Image.fromarray(arr).crop(box)
    os.makedirs(W + f'cut/{slug}', exist_ok=True)
    fn = f'cut/{slug}/{pid}.png'; c.save(W + fn)
    kfrac = float(keep.mean())
    score = main - 0.35 * touch - abs(kfrac - 0.22)
    rec.update({'ok': True, 'box': [int(b) for b in box], 'src_w': int(Wd), 'src_h': int(H), 'png': fn, 'w': c.width, 'h': c.height, 'touch': touch, 'main': round(main, 3), 'kfrac': round(kfrac, 3), 'score': round(score, 3)})
    return rec

for slug, lf, pid in jobs:
    try: rec = process(slug, lf, pid)
    except Exception as e: rec = {'photo_id': pid, 'ok': False, 'err': repr(e)[:100]}
    res.append([slug, rec])
    json.dump(res, open(sys.argv[2], 'w'))
