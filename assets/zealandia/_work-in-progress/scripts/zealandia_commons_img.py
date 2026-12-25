"""Download standard-size thumbnails for the Commons files in commons.json (through the shared rate limiter) and
save them reduced to at most 1400 px in work/commons/img/."""
import sys, io, hashlib, urllib.parse
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from ratelimit import wm_get
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

d = load('commons.json', {})
os.makedirs(WORK + 'commons/img', exist_ok=True)
pre = 'https://upload.wikimedia.org/wikipedia/commons/'
for t, r in d.items():
    if r.get('fail') or not r.get('url_original'): continue
    if r.get('img') and os.path.exists(WORK + r['img']): continue
    if r.get('img_tries', 0) >= 2: continue
    r['img_tries'] = r.get('img_tries', 0) + 1
    if not r['url_original'].startswith(pre): print('SKIP', t); continue
    path = r['url_original'][len(pre):]; name = path.split('/')[-1]
    ow = r.get('original_w') or 9999
    widths = [w for w in (1920, 1280, 960, 500) if w < ow] or [500, 330]
    widths = widths[:3]
    ok = False; err = ''
    for w in widths:
        u = f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{path}/{w}px-{name}'
        if not name.lower().endswith(('.jpg', '.jpeg')): u += '.jpg' if name.lower().endswith(('.tif', '.tiff')) else ''
        try:
            raw = wm_get(u, tries=2)
            im = Image.open(io.BytesIO(raw)).convert('RGB'); im.thumbnail((1400, 1400))
            fn = 'commons/img/' + hashlib.md5(t.encode()).hexdigest()[:12] + '.jpg'
            im.save(WORK + fn, quality=90)
            r['img'] = fn; r['w'], r['h'] = im.size; r['url_downloaded'] = u; ok = True; break
        except Exception as e:
            err = repr(e)[:90]
    if not ok: r['img_fail'] = err
    print('ok' if ok else 'FAIL ' + err, t[:80], flush=True)
    save('commons.json', d)
print('DONE')
