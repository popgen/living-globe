#!/usr/bin/env python3
"""One background-removal batch in its own process (so all model memory is freed on exit). Usage: cut_batch.py in.json out.json"""
import sys, json, os, time, resource
import numpy as np
from PIL import Image
from scipy import ndimage
import onnxruntime as ort
W = '/home/claude/packs/boulders-beach/work'
GROUP = {'african-penguin', 'cape-cormorant', 'greater-crested-tern', 'brown-fur-seal'}
batch = json.load(open(sys.argv[1])); out = {}
so = ort.SessionOptions(); so.enable_cpu_mem_arena = False; so.enable_mem_pattern = False; so.intra_op_num_threads = 2; so.inter_op_num_threads = 1
from rembg.sessions import sessions_class
from rembg import remove
cls = [c for c in sessions_class if c.name() == 'isnet-general-use'][0]
sess = cls('isnet-general-use', so)
def one(slug, pid, src=None, tag=''):
    src = src or f'{W}/dl/{slug}/{pid}.jpg'; rec = {'ok': False}
    try:
        im = Image.open(src).convert('RGB'); cut = remove(im, session=sess); arr = np.array(cut); a = arr[:, :, 3] > 128
        H, Wd = a.shape; frac = float(a.mean()); rec.update({'frac': round(frac, 4), 'W': Wd, 'H': H})
        if frac < 0.004 or frac > 0.85: rec['why'] = 'frac'; return rec
        lab, n = ndimage.label(a)
        sizes = ndimage.sum(a, lab, range(1, n + 1)); k = int(np.argmax(sizes)) + 1
        r = max(3, round(0.006 * max(H, Wd)))
        dl, dn = ndimage.label(ndimage.binary_dilation(a, iterations=r))
        keep = (dl == dl[lab == k][0]) & a
        keep2 = ndimage.binary_dilation(keep, iterations=2)
        ys, xs = np.where(keep); touch = [int(xs.min() <= 2), int(ys.min() <= 2), int(xs.max() >= Wd - 3), int(ys.max() >= H - 3)]
        arr2 = arr.copy(); arr2[:, :, 3] = np.where(keep2, arr[:, :, 3], 0)
        c = Image.fromarray(arr2).crop((max(0, xs.min() - 2), max(0, ys.min() - 2), min(Wd, xs.max() + 3), min(H, ys.max() + 3)))
        os.makedirs(f'{W}/cut/{slug}', exist_ok=True); fn = f'{W}/cut/{slug}/{pid}{tag}.png'; c.save(fn)
        kf = float(keep.sum() / a.sum())
        rec.update({'ok': True, 'png': fn, 'w': c.width, 'h': c.height, 'touch': touch, 'keepfrac': round(kf, 3), 'subject_frac': round(float(keep.mean()), 4),
                    'score': round(kf - 0.35 * sum(touch) - abs(float(keep.mean()) - 0.22), 3), 'ncomp': int(n)})
        if slug in GROUP:
            big = [i + 1 for i, s in enumerate(sizes) if s >= 0.12 * sizes.max()]
            if len(big) >= 2:
                kg = np.isin(lab, big); kg2 = ndimage.binary_dilation(kg, iterations=2); ys, xs = np.where(kg)
                arr3 = arr.copy(); arr3[:, :, 3] = np.where(kg2, arr[:, :, 3], 0)
                g = Image.fromarray(arr3).crop((max(0, xs.min() - 2), max(0, ys.min() - 2), min(Wd, xs.max() + 3), min(H, ys.max() + 3)))
                gfn = f'{W}/cut/{slug}/{pid}{tag}-group.png'; g.save(gfn)
                rec['group'] = {'png': gfn, 'w': g.width, 'h': g.height, 'n': len(big), 'touch': [int(xs.min() <= 2), int(ys.min() <= 2), int(xs.max() >= Wd - 3), int(ys.max() >= H - 3)]}
    except Exception as e:
        rec['why'] = repr(e)[:120]
    return rec
t0 = time.time()
for it in batch:
    slug, pid = it['slug'], it['pid']
    out.setdefault(slug, {})[str(pid) + it.get('tag', '')] = one(slug, pid, it.get('src'), it.get('tag', ''))
    json.dump(out, open(sys.argv[2], 'w'))
print(f'{len(batch)} images {time.time() - t0:.0f}s peak_rss_MB {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}', flush=True)
