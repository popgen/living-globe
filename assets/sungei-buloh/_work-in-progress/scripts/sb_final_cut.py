"""Final cutouts for the chosen candidates: re-cut from a crop of the full-resolution original so the animal fills the frame, with straight (not premultiplied) colour. Falls back to the candidate cut."""
import sys, json, os, io, time
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import heavy_cpu, inat_photo
import numpy as np
from PIL import Image
from scipy import ndimage
W = '/home/claude/packs/sungei-buloh/work/'
picks = json.load(open(W + 'data/picks.json')); cuts = json.load(open(W + 'data/cuts.json')); choices = json.load(open(W + 'data/choices.json'))
P = W + 'data/final.json'
final = json.load(open(P)) if os.path.exists(P) else {}
only = set(sys.argv[1:])
def locate(large, cand, row=None):
    """Find where the candidate crop sits in the 1024 px photo: recorded bbox if there is one, else masked template matching."""
    if row and row.get('bbox'): return int(row['bbox'][0]), int(row['bbox'][1])
    import cv2
    L = np.asarray(large).astype(np.float32); C = np.asarray(cand).astype(np.float32); al = C[:, :, 3]
    m = (al >= 250).astype(np.float32)
    if m.sum() < 30: m = (al >= 200).astype(np.float32)
    if m.sum() < 30 or C.shape[0] > L.shape[0] or C.shape[1] > L.shape[1]: return None
    T = np.clip(C[:, :, :3] * 255.0 / np.maximum(al, 1)[:, :, None], 0, 255)
    res = cv2.matchTemplate(L, T, cv2.TM_SQDIFF, mask=np.dstack([m, m, m]))
    mn, _, loc, _ = cv2.minMaxLoc(res)
    if mn / (m.sum() * 3) > 40: return None
    return int(loc[0]), int(loc[1])
def tighten(a):
    a = a.astype(np.float32); return np.clip((a - 35) * 255.0 / 190.0, 0, 255).astype(np.uint8)
todo = []
RP = W + 'data/redo.json'
redo = set(json.load(open(RP))) if os.path.exists(RP) else set()
if redo: os.remove(RP)
def sig(c, p): return (c['pose'], p['photo_id'], c.get('erase') or '')
for slug, ch in choices.items():
    if only and slug not in only: continue
    if slug in redo or slug in only: final[slug] = []
    want = {sig(c, picks[slug][c['idx'] - 1]) for c in ch['cutouts']}
    final[slug] = [r for r in final.get(slug, []) if (r['pose'], r['photo_id'], r.get('erase') or '') in want]
    have = {(r['pose'], r['photo_id'], r.get('erase') or '') for r in final[slug]}
    for c in ch['cutouts']:
        p = picks[slug][c['idx'] - 1]
        if sig(c, p) in have: continue
        todo.append((slug, c, p))
print('todo', len(todo), flush=True)
# downloads first (no CPU lock needed)
for slug, c, p in todo:
    fn = W + f'orig/{slug}/{p["photo_id"]}.jpg'
    if os.path.exists(fn): continue
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    try:
        raw = inat_photo(p['url_original']); im = Image.open(io.BytesIO(raw)); im.load(); im.convert('RGB').save(fn, quality=95)
    except Exception as e: print('orig fail', slug, p['photo_id'], repr(e)[:80], flush=True)
sess = None
B = 40
MAXB = int(os.environ.get('MAX_BATCHES', '999'))
for i in range(0, min(len(todo), B * MAXB), B):
    with heavy_cpu():
        if sess is None:
            from rembg import remove, new_session
            sess = new_session('isnet-general-use')
        for slug, c, p in todo[i:i + B]:
            cr = [r for r in cuts.get(slug, []) if r['photo_id'] == p['photo_id']]
            row = {'pose': c['pose'], 'faces': c['faces'], 'note': c.get('note'), 'photo_id': p['photo_id'], 'idx': c['idx'], 'erase': c.get('erase')}
            try:
                large = Image.open(p['local']).convert('RGB'); cand = Image.open(cr[0]['png']).convert('RGBA')
                off = locate(large, cand, cr[0])
                out = None; method = None
                ofn = W + f'orig/{slug}/{p["photo_id"]}.jpg'
                if off and os.path.exists(ofn):
                    orig = Image.open(ofn).convert('RGB'); s = orig.width / large.width
                    if s >= 1.0:
                        x0, y0 = off[0] * s, off[1] * s; bw, bh = cand.width * s, cand.height * s
                        mx, my = max(24, 0.3 * bw), max(24, 0.3 * bh)
                        box = (int(max(0, x0 - mx)), int(max(0, y0 - my)), int(min(orig.width, x0 + bw + mx)), int(min(orig.height, y0 + bh + my)))
                        crop = orig.crop(box)
                        mask = np.asarray(remove(crop, session=sess, only_mask=True).convert('L'))
                        a = mask > 100
                        # expected region: the candidate alpha, scaled into crop coordinates
                        exp = np.zeros(a.shape, bool)
                        ca = cand.split()[3].resize((max(1, int(round(bw))), max(1, int(round(bh)))), Image.BILINEAR)
                        ex, ey = int(round(x0 - box[0])), int(round(y0 - box[1])); ca = np.asarray(ca) > 100
                        hh, ww = min(ca.shape[0], exp.shape[0] - ey), min(ca.shape[1], exp.shape[1] - ex)
                        exp[ey:ey + hh, ex:ex + ww] = ca[:hh, :ww]
                        it = max(2, int(round(3 * s)))
                        lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=it))
                        if n:
                            ov = ndimage.sum(exp & a, lab, range(1, n + 1)); k = int(np.argmax(ov)); keep = a & (lab == k + 1)
                            # drop loose pieces (reflections, neighbours) that were not part of the candidate cut
                            rl, rn = ndimage.label(keep)
                            if rn > 1:
                                expd = ndimage.binary_dilation(exp, iterations=max(3, int(round(4 * s))))
                                ar = ndimage.sum(keep, rl, range(1, rn + 1)); ins = ndimage.sum(keep & expd, rl, range(1, rn + 1))
                                good = [j + 1 for j in range(rn) if ins[j] >= 0.5 * ar[j]]
                                if good: keep = np.isin(rl, good)
                            iou = float((keep & exp).sum() / max(1, (keep | exp).sum()))
                            if iou > 0.6:
                                al = np.where(ndimage.binary_dilation(keep, iterations=2), tighten(mask), 0).astype(np.uint8)
                                rgba = np.dstack([np.asarray(crop), al]); ys, xs = np.where(al > 8)
                                out = Image.fromarray(rgba).crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)); method = 'recut from the full-resolution original'; row['iou_with_candidate'] = round(iou, 2); row['scale'] = round(s, 2)
                if out is None and off:
                    sub = np.asarray(large.crop((off[0], off[1], off[0] + cand.width, off[1] + cand.height))); al = tighten(np.asarray(cand)[:, :, 3])
                    out = Image.fromarray(np.dstack([sub, al])); method = 'candidate cut from the 1024 px photo'
                if out is None:
                    out = cand; method = 'candidate cut from the 1024 px photo (premultiplied edges)'
                if c.get('erase'):
                    arr = np.array(out)
                    for bx in c['erase'].split('|'):
                        x0, y0, x1, y1 = [float(v) for v in bx.split(',')]
                        arr[int(y0 * arr.shape[0]):int(round(y1 * arr.shape[0])), int(x0 * arr.shape[1]):int(round(x1 * arr.shape[1])), 3] = 0
                    ys, xs = np.where(arr[:, :, 3] > 8)
                    out = Image.fromarray(arr).crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
                out.thumbnail((640, 640), Image.LANCZOS)
                d = W + f'final/{slug}'; os.makedirs(d, exist_ok=True); fn = f'{d}/{slug}-cutout-{c["pose"]}.webp'
                out.save(fn, quality=88, method=6); row.update({'file': fn, 'w': out.width, 'h': out.height, 'method': method, 'bytes': os.path.getsize(fn)})
            except Exception as e:
                row['err'] = repr(e)[:160]
            final.setdefault(slug, []).append(row)
            print(slug, row.get('pose'), row.get('method'), row.get('w'), row.get('h'), row.get('iou_with_candidate'), row.get('err'), flush=True)
    json.dump(final, open(P + '.tmp', 'w'), indent=1); os.replace(P + '.tmp', P)
json.dump(final, open(P + '.tmp', 'w'), indent=1); os.replace(P + '.tmp', P)
print('DONE')
