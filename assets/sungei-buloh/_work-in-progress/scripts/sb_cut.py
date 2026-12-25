"""Step 2: background removal on candidate photos, one batch (<=60 images) per CPU lock hold. Writes cut/<slug>/<photo_id>.png and data/cuts.json."""
import sys, json, os, time
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import heavy_cpu
import numpy as np
from PIL import Image
from scipy import ndimage
W = '/home/claude/packs/sungei-buloh/work/'
picks = json.load(open(W + 'data/picks.json')); h = json.load(open(W + 'data/harvest.json'))
P = W + 'data/cuts.json'
cuts = json.load(open(P)) if os.path.exists(P) else {}
only = set(sys.argv[1:])
todo = []
for slug, ps in picks.items():
    if not h[slug]['folder'].startswith('wildlife'): continue
    if only and slug not in only: continue
    done = {r['photo_id'] for r in cuts.get(slug, [])}
    for p in ps:
        if p['photo_id'] not in done: todo.append((slug, p))
print('todo', len(todo), flush=True)
sess = None
def one(slug, p):
    im = Image.open(p['local']).convert('RGB')
    cut = remove(im, session=sess); arr = np.array(cut); a = arr[:, :, 3] > 100
    frac = float(a.mean()); row = {'photo_id': p['photo_id'], 'frac': round(frac, 3), 'png': None}
    if frac < 0.004 or frac > 0.85: return row
    closed = ndimage.binary_dilation(a, iterations=3)
    lab, n = ndimage.label(closed)
    if n == 0: return row
    sizes = ndimage.sum(a, lab, range(1, n + 1)); k = int(np.argmax(sizes)); keep = a & (lab == k + 1)
    ys, xs = np.where(keep); H, Wd = a.shape
    touch = int(xs.min() <= 2) + int(ys.min() <= 2) + int(xs.max() >= Wd - 3) + int(ys.max() >= H - 3)
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
    c = Image.fromarray(arr).crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    d = W + f'cut/{slug}'; os.makedirs(d, exist_ok=True); fn = f'{d}/{p["photo_id"]}.png'; c.save(fn)
    row.update({'png': fn, 'bbox': [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], 'touch': touch, 'main_share': round(float(sizes.max() / a.sum()), 3), 'w': c.width, 'h': c.height, 'parts': int(n)})
    return row
B = 60
MAXB = int(os.environ.get('MAX_BATCHES', '999'))
for i in range(0, min(len(todo), B * MAXB), B):
    t0 = time.time()
    with heavy_cpu():
        t1 = time.time()
        if sess is None:
            from rembg import remove, new_session
            sess = new_session('isnet-general-use')
        for slug, p in todo[i:i + B]:
            try: row = one(slug, p)
            except Exception as e: row = {'photo_id': p['photo_id'], 'png': None, 'err': repr(e)[:100]}
            cuts.setdefault(slug, []).append(row)
    json.dump(cuts, open(P + '.tmp', 'w'), indent=0); os.replace(P + '.tmp', P)
    print(f'batch {i // B + 1}: {len(todo[i:i + B])} images, waited {t1 - t0:.0f}s, ran {time.time() - t1:.0f}s', flush=True)
    time.sleep(2)
print('DONE')
