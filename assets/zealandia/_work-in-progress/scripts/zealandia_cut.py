"""Background removal for animal cutout candidates. Holds the shared CPU lock for at most ~50 images at a time.
Writes work/cut/<slug>/<photo_id>.png (cropped RGBA) and work/data/cuts.json."""
import sys, time, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from ratelimit import heavy_cpu
import numpy as np
from PIL import Image
from scipy import ndimage

BATCH = 60
SP = {s['slug']: s for s in species()}
sess = None


def cut_one(src, dst):
    global sess
    from rembg import remove, new_session
    if sess is None: sess = new_session('isnet-general-use')
    im = Image.open(src).convert('RGB')
    out = remove(im, session=sess)
    arr = np.array(out); a = arr[:, :, 3] > 128
    frac = float(a.mean())
    if frac < 0.004 or frac > 0.9: return {'ok': False, 'frac': round(frac, 4)}
    lab, n = ndimage.label(a)
    sizes = ndimage.sum(a, lab, range(1, n + 1)); k = int(np.argmax(sizes))
    keep = lab == k + 1
    big = float(sizes.max() / a.sum())
    ys, xs = np.where(keep); H, W = a.shape
    touch = int(sum([xs.min() <= 2, ys.min() <= 2, xs.max() >= W - 3, ys.max() >= H - 3]))
    soft = ndimage.binary_dilation(keep, iterations=3)       # keep the soft edge of the main piece only
    arr[:, :, 3] = np.where(soft, arr[:, :, 3], 0)
    c = Image.fromarray(arr).crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    os.makedirs(os.path.dirname(dst), exist_ok=True); c.save(dst)
    solid = float(keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1].mean())
    score = big - 0.35 * touch - abs(frac - 0.22) + 0.15 * min(1.0, max(c.size) / 640)
    return {'ok': True, 'frac': round(frac, 4), 'big': round(big, 3), 'touch': touch, 'w': c.width, 'h': c.height, 'solid': round(solid, 3),
            'src_w': W, 'src_h': H, 'score': round(float(score), 3)}


C = load('cuts.json', {})
idle = 0
while True:
    D = load('downloads.json', {})
    LIMITS = load('cut_limits.json', {}); PRIO = load('cut_priority.json', [])
    pend = []
    order = [x for x in PRIO if x in D] + [x for x in D if x not in PRIO]
    for slug in order:
        rows = D[slug]
        if slug not in SP or not is_animal(SP[slug]): continue
        for r in rows[:LIMITS.get(slug, 999)]:
            key = f"{slug}/{r['photo_id']}"
            if key not in C: pend.append((key, slug, r))
    if not pend:
        if os.path.exists(DATA + 'download.done') or idle > 60: break
        idle += 1; time.sleep(15); continue
    idle = 0
    t0 = time.time()
    with heavy_cpu():
        t1 = time.time()
        # recompute at lock time so that late changes to the priority and limit files apply
        D = load('downloads.json', {}); LIMITS = load('cut_limits.json', {}); PRIO = load('cut_priority.json', [])
        pend = []
        for slug in [x for x in PRIO if x in D] + [x for x in D if x not in PRIO]:
            if slug not in SP or not is_animal(SP[slug]): continue
            for r in D[slug][:LIMITS.get(slug, 999)]:
                key = f"{slug}/{r['photo_id']}"
                if key not in C: pend.append((key, slug, r))
        batch = pend[:BATCH]
        for key, slug, r in batch:
            try:
                C[key] = dict(cut_one(WORK + r['file'], WORK + f"cut/{slug}/{r['photo_id']}.png"), slug=slug, photo_id=r['photo_id'], src=r['file'], png=f"cut/{slug}/{r['photo_id']}.png")
            except Exception as e:
                C[key] = {'ok': False, 'err': repr(e)[:100], 'slug': slug, 'photo_id': r['photo_id']}
        save('cuts.json', C)
        sess = None; import gc; gc.collect()   # free the model's memory while other sites take their turn
    print(f'batch {len(batch)} waited {t1 - t0:.0f}s ran {time.time() - t1:.0f}s; done {len(C)}; pending {len(pend) - len(batch)}', flush=True)
    time.sleep(2)   # give other sites a turn
print('DONE')
