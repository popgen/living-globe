#!/usr/bin/env python3
"""Single Commons worker (one request at a time through the shared limiter).
Priority 1: file pages (licence, author, description) for titles approved in commons/keep.json.  Priority 2: next candidate thumbnail from commons/queue.txt.
Stops when both are exhausted or commons/STOP exists."""
import sys, os, json, hashlib, urllib.parse, io, re, glob, html, time
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W = '/home/claude/packs/boulders-beach/work/commons'; ST = W + '/site.json'; MT = W + '/meta.json'
def load(p, d):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return d
def save(p, o): json.dump(o, open(p + '.tmp', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); os.replace(p + '.tmp', p)
def strip(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', s or '', flags=re.S)))).strip()
sizes = {}
for f in glob.glob(W + '/cat/*.html'):
    h = open(f, encoding='utf-8').read().replace('&#95;', '_')
    for b in re.findall(r'<li class="gallerybox".*?</li>', h, re.S):
        t = re.search(r'href="/wiki/File:([^"]+)"', b); sz = re.search(r'([\d,]+) × ([\d,]+)', b)
        if t and sz: sizes[html.unescape(urllib.parse.unquote(t.group(1))).replace('_', ' ')] = (int(sz.group(1).replace(',', '')), int(sz.group(2).replace(',', '')))
def page(title):
    q = urllib.parse.quote(title.replace(' ', '_')); url = 'https://commons.wikimedia.org/wiki/File:' + q
    h = wm_get(url, tries=3).decode('utf-8', 'replace').replace('&#95;', '_')
    m = re.search(r'<div class="fullMedia">.*?href="([^"]+)"', h, re.S) or re.search(r'href="((?:https:)?//upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"', h)
    orig = html.unescape(m.group(1)).split('?')[0] if m else None
    if orig and orig.startswith('//'): orig = 'https:' + orig
    lics = [strip(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', h, re.S)]
    links = [strip(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)</span>', h, re.S)]
    attr = re.search(r'class="licensetpl_attr"[^>]*>(.*?)</span>', h, re.S)
    def cell(i):
        m = re.search(r'id="' + i + r'".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S); return strip(m.group(1)) if m else None
    mm = re.search(r'class="fileInfo">\(([\d,]+) × ([\d,]+) pixels', h) or re.search(r'(\d[\d,]*) × (\d[\d,]*) pixels', h)
    geo = re.search(r'data-lat="([-\d.]+)"[^>]*data-lon="([-\d.]+)"', h) or re.search(r'"lat":([-\d.]+),"lon":([-\d.]+)', h)
    return {'title': title, 'source_page': url, 'url_original': orig, 'licenses': lics, 'license_links': links, 'attribution_requested': strip(attr.group(1)) if attr else None,
            'author': cell('fileinfotpl_aut'), 'date': (cell('fileinfotpl_date') or '')[:80] or None, 'commons_description': (cell('fileinfotpl_desc') or '')[:600] or None,
            'source_field': (cell('fileinfotpl_src') or '')[:300] or None, 'original_w': int(mm.group(1).replace(',', '')) if mm else None, 'original_h': int(mm.group(2).replace(',', '')) if mm else None,
            'geo': [float(geo.group(1)), float(geo.group(2))] if geo else None}
def thumb(topic, title):
    name = title.replace(' ', '_'); md = hashlib.md5(name.encode('utf-8')).hexdigest(); q = urllib.parse.quote(name)
    ow, oh = sizes.get(title, (None, None))
    if ow is None: widths = [1280, 960]
    elif oh and ow / oh > 2.2: widths = [w for w in (1920, 1280, 960) if w < ow]
    elif oh and oh > ow: widths = [w for w in (960,) if w < ow]
    else: widths = [w for w in (1280, 960) if w < ow]
    ext = name.rsplit('.', 1)[-1].lower()
    rec = {'topic': topic, 'title': title, 'original_w': ow, 'original_h': oh, 'ok': False,
           'url_original': f'https://upload.wikimedia.org/wikipedia/commons/{md[0]}/{md[:2]}/{q}', 'source_page': 'https://commons.wikimedia.org/wiki/File:' + q}
    if not widths: rec['why'] = 'original too small for a standard thumbnail'; return rec
    for w in widths[:2]:
        u = f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{md[0]}/{md[:2]}/{q}/{w}px-{q}' + ('' if ext in ('jpg', 'jpeg', 'png') else '.jpg')
        try:
            raw = wm_get(u, tries=2); im = Image.open(io.BytesIO(raw)); im.load()
            out = f'{W}/img/{hashlib.md5(title.encode()).hexdigest()[:10]}.{"png" if im.format == "PNG" else "jpg"}'
            open(out, 'wb').write(raw); rec.update({'ok': True, 'img': out, 'w': im.width, 'h': im.height, 'url_downloaded': u}); rec.pop('why', None); break
        except Exception as e: rec['why'] = repr(e)[:100]
    return rec
while not os.path.exists(W + '/STOP'):
    st = load(ST, {}); mt = load(MT, {}); keep = load(W + '/keep.json', {})
    job = None
    for t in keep:
        if t not in mt: job = ('page', t); break
    if not job:
        for line in open(W + '/queue.txt', encoding='utf-8'):
            if '|' not in line: continue
            topic, title = [x.strip() for x in line.rstrip('\n').split('|', 1)]
            if title not in st: job = ('thumb', topic, title); break
    if not job:
        if os.path.exists(W + '/FINISH'): break
        time.sleep(20); continue
    if job[0] == 'page':
        try: r = page(job[1]); print('meta', r['licenses'], '|', (r['author'] or '')[:40], '|', job[1][:60], flush=True)
        except Exception as e: r = {'title': job[1], 'fail': repr(e)[:120]}; print('META FAIL', job[1][:70], repr(e)[:80], flush=True)
        mt = load(MT, {}); mt[job[1]] = r; save(MT, mt)
    else:
        r = thumb(job[1], job[2]); st = load(ST, {}); st[job[2]] = r; save(ST, st)
        print('ok  ' if r['ok'] else 'FAIL', job[2][:70], r.get('w'), r.get('why', ''), flush=True)
print('DONE', flush=True)
