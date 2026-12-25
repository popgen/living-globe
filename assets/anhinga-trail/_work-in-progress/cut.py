"""Step 2: background removal on candidate photos. Usage: cut.py <max_per_species> [slug ...]
Writes cut/<slug>/<photo_id>.png (cropped RGBA at the 'large' resolution) and cut.json. Holds the shared CPU lock in batches."""
import sys, json, os, time
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import heavy_cpu
from scipy import ndimage
W = '/home/claude/packs/anhinga-trail/work'
MAXN = int(sys.argv[1]); only = sys.argv[2:]
CP = W + '/cut.json'
def load(): return json.load(open(CP)) if os.path.exists(CP) else {}
def todo():
    """Queue from cut_priority.json: {slug: [k, ...]} where k indexes the downloaded candidates, best first.
    Breadth first, two per species per round, in file order (signature species first)."""
    H = json.load(open(W + '/harvest.json')); C = load(); PR = json.load(open(W + '/cut_priority.json')); jobs = []
    for order, (slug, ks) in enumerate(PR.items()):
        if only and slug not in only: continue
        done = {r['photo_id'] for r in C.get(slug, [])}
        loc = [c for c in H[slug]['cands'] if c.get('local')]
        for rank, k in enumerate(ks[:MAXN]):
            if k < len(loc) and loc[k]['photo_id'] not in done: jobs.append((rank // 2, order, rank, slug, loc[k]))
    jobs.sort(key=lambda j: j[:3])
    return [(s, c) for _, _, _, s, c in jobs]
sess = None
def cut_one(slug, c):
    im = Image.open(f'{W}/{c["local"]}').convert('RGB')
    out = remove(im, session=sess); arr = np.array(out); a = arr[:, :, 3] > 128
    frac = float(a.mean()); row = {'photo_id': c['photo_id'], 'frac': round(frac, 3), 'ok': False, 'iw': im.width, 'ih': im.height}
    if frac < 0.008 or frac > 0.85: return row
    lab, n = ndimage.label(a)
    if n == 0: return row
    sizes = ndimage.sum(a, lab, range(1, n + 1)); k = int(np.argmax(sizes)); big = lab == k + 1
    ys, xs = np.where(big); H_, W_ = a.shape
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    mx = int(0.06 * (x1 - x0 + 1)) + 2; my = int(0.06 * (y1 - y0 + 1)) + 2
    keep = big.copy()
    for i in range(n):
        if i == k or sizes[i] < 0.012 * sizes[k]: continue
        yy, xx = np.where(lab == i + 1)
        if xx.min() >= x0 - mx and xx.max() <= x1 + mx and yy.min() >= y0 - my and yy.max() <= y1 + my: keep |= (lab == i + 1)
    ys, xs = np.where(keep)
    touch = int(sum([xs.min() <= 2, ys.min() <= 2, xs.max() >= W_ - 3, ys.max() >= H_ - 3]))
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
    crop = Image.fromarray(arr).crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    os.makedirs(f'{W}/cut/{slug}', exist_ok=True); fn = f'cut/{slug}/{c["photo_id"]}.png'; crop.save(f'{W}/{fn}')
    solid = float(keep.sum() / max(1, a.sum()))
    score = solid - 0.35 * touch - abs(frac - 0.22) + min(0.2, max(crop.size) / 3000)
    row.update({'ok': True, 'png': fn, 'w': crop.width, 'h': crop.height, 'touch': touch, 'solid': round(solid, 3), 'score': round(score, 3)})
    return row
while True:
    jobs = todo()
    if not jobs: break
    batch = jobs[:50]; t = time.time()
    with heavy_cpu():
        t1 = time.time()
        if sess is None:
            from rembg import remove, new_session
            sess = new_session('isnet-general-use')
        res = []
        for slug, c in batch:
            try: res.append((slug, cut_one(slug, c)))
            except Exception as e: res.append((slug, {'photo_id': c['photo_id'], 'ok': False, 'err': repr(e)[:80]}))
    C = load()
    for slug, r in res: C.setdefault(slug, []).append(r)
    json.dump(C, open(CP + '.tmp', 'w')); os.replace(CP + '.tmp', CP)
    print(time.strftime('%H:%M:%S'), 'batch', len(batch), 'waited %.0fs' % (t1 - t), 'ran %.0fs' % (time.time() - t1), 'left', len(jobs) - len(batch), sorted({s for s, _ in batch}), flush=True)
    time.sleep(2)
print('DONE', flush=True)
