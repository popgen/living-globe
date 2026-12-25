#!/usr/bin/env python3
"""Download Commons files as standard-size thumbnails from thumb.wikimedia.org (shared rate limiter). Usage: commons_dl.py titles.txt ..."""
import sys, os, json, hashlib, urllib.parse, io, re, glob, html
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W = '/home/claude/packs/boulders-beach/work/commons'; ST = W + '/site.json'; os.makedirs(W + '/img', exist_ok=True)
st = json.load(open(ST)) if os.path.exists(ST) else {}
def save(): json.dump(st, open(ST + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(ST + '.tmp', ST)
# original sizes from cached category pages
sizes = {}
for f in glob.glob(W + '/cat/*.html'):
    h = open(f, encoding='utf-8').read().replace('&#95;', '_')
    for b in re.findall(r'<li class="gallerybox".*?</li>', h, re.S):
        t = re.search(r'href="/wiki/File:([^"]+)"', b); sz = re.search(r'([\d,]+) × ([\d,]+)', b)
        if t and sz: sizes[html.unescape(urllib.parse.unquote(t.group(1))).replace('_', ' ')] = (int(sz.group(1).replace(',', '')), int(sz.group(2).replace(',', '')))
todo = []
for fn in sys.argv[1:]:
    for line in open(fn, encoding='utf-8'):
        line = line.rstrip('\n')
        if '|' not in line: continue
        topic, title = line.split('|', 1); todo.append((topic.strip(), title.strip()))
for topic, title in todo:
    if title in st and st[title].get('ok'): continue
    name = title.replace(' ', '_'); md = hashlib.md5(name.encode('utf-8')).hexdigest(); q = urllib.parse.quote(name)
    ow, oh = sizes.get(title, (None, None))
    if ow is None: widths = [1280, 960]
    elif oh and ow / oh > 2.2: widths = [w for w in (1920, 1280, 960) if w < ow]
    elif oh and oh > ow: widths = [w for w in (960,) if w < ow]
    else: widths = [w for w in (1280, 960) if w < ow]
    ext = name.rsplit('.', 1)[-1].lower()
    rec = {'topic': topic, 'title': title, 'original_w': ow, 'original_h': oh, 'ok': False,
           'url_original': f'https://upload.wikimedia.org/wikipedia/commons/{md[0]}/{md[:2]}/{q}',
           'source_page': 'https://commons.wikimedia.org/wiki/File:' + q}
    if not widths: rec['why'] = 'original too small for a standard thumbnail'; st[title] = rec; save(); print('SMALL', title, flush=True); continue
    for w in widths[:2]:
        u = f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{md[0]}/{md[:2]}/{q}/{w}px-{q}' + ('' if ext in ('jpg', 'jpeg', 'png') else '.jpg')
        try:
            raw = wm_get(u, tries=2)
            im = Image.open(io.BytesIO(raw)); im.load()
            idx = len([1 for v in st.values() if v.get('img')]) + 1
            out = f'{W}/img/{hashlib.md5(title.encode()).hexdigest()[:10]}.{"png" if im.format == "PNG" else "jpg"}'
            open(out, 'wb').write(raw)
            rec.update({'ok': True, 'img': out, 'w': im.width, 'h': im.height, 'url_downloaded': u}); break
        except Exception as e:
            rec['why'] = repr(e)[:100]
    st[title] = rec; save()
    print('ok ' if rec['ok'] else 'FAIL', title[:70], rec.get('w'), rec.get('why', '') if not rec['ok'] else '', flush=True)
print('DONE', flush=True)
