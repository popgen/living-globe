"""For each Commons title: read the file page (licence etc.), then download a standard-size thumbnail from thumb.wikimedia.org. All through the shared limiter."""
import sys, json, os, re, html, io, urllib.parse, urllib.error
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W = '/home/claude/packs/sungei-buloh/work/'
P = W + 'data/commons.json'
def strip(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
def ok_lic(s):
    t = s.lower().replace('-', ' '); w = t.split()
    if 'nc' in w or 'nd' in w: return False
    return t.startswith('cc0') or t.startswith('cc by') or 'public domain' in t or t.startswith('pd') or t.startswith('cc zero')
def get(u, tries=3):
    try: return wm_get(u, tries=tries)
    except urllib.error.HTTPError as e:
        raise
def meta(t):
    page = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(t.replace(' ', '_'))
    h = get(page).decode('utf-8', 'replace').replace('&#95;', '_')
    m = re.search(r'<div class="fullMedia">.*?href="([^"]+)"', h, re.S) or re.search(r'href="((?:https:)?//upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"', h)
    orig = html.unescape(m.group(1)); orig = ('https:' + orig) if orig.startswith('//') else orig; orig = orig.split('?')[0]
    shorts = [strip(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', h, re.S)]
    links = [strip(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)</span>', h, re.S)]
    pairs = list(zip(shorts, links + [None] * len(shorts)))
    good = [p for p in pairs if ok_lic(p[0])]; cc = [p for p in good if p[0].lower().startswith('cc')]
    pick = (cc or good or [(None, None)])[0]
    aut = re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S); dat = re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
    des = re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S); attr = re.search(r'class="licensetpl_attr"[^>]*>(.*?)</span>', h, re.S)
    ow = oh = None; mm = re.search(r'(\d[\d,]*) × (\d[\d,]*) pixels, file size', h) or re.search(r'(\d[\d,]*) × (\d[\d,]*) pixels', h)
    if mm: ow, oh = int(mm.group(1).replace(',', '')), int(mm.group(2).replace(',', ''))
    cats = [html.unescape(urllib.parse.unquote(c)).replace('_', ' ') for c in re.findall(r'<a href="/wiki/Category:([^"#]+)"', h.split('id="catlinks"')[-1])] if 'id="catlinks"' in h else []
    coord = re.search(r'class="geo"[^>]*>([-\d.]+);\s*([-\d.]+)<', h)
    return {'title': t, 'source_page': page, 'url_original': orig, 'original_w': ow, 'original_h': oh,
        'license': pick[0], 'license_url': pick[1], 'all_licenses': shorts, 'license_in_policy': bool(pick[0]),
        'author': strip(aut.group(1)) if aut else None, 'attribution_requested': strip(attr.group(1)) if attr else None,
        'date': strip(dat.group(1))[:60] if dat else None, 'commons_description': strip(des.group(1))[:500] if des else None,
        'categories': cats[:25], 'coords': [float(coord.group(1)), float(coord.group(2))] if coord else None}
def thumb(r):
    o = r['url_original']; pre = 'https://upload.wikimedia.org/wikipedia/commons/'
    if not o.startswith(pre) or not re.search(r'\.jpe?g$', o, re.I): return 'not a jpeg on commons'
    path = o[len(pre):]; name = path.split('/')[-1]; ow, oh = r.get('original_w') or 0, r.get('original_h') or 0
    if ow and oh and ow / oh > 2.2: ws = [1920, 1280, 960]
    elif ow >= oh: ws = [1280, 960]
    else: ws = [960]
    ws = [w for w in ws if not ow or w < ow] or [960]
    err = None
    for w in ws[:2]:
        u = f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{path}/{w}px-{name}'
        try:
            raw = get(u, tries=2); im = Image.open(io.BytesIO(raw)).convert('RGB')
            fn = W + 'commons/img/' + re.sub(r'[^A-Za-z0-9_.-]', '_', r['title']); os.makedirs(os.path.dirname(fn), exist_ok=True)
            im.save(fn, quality=92); r['local'] = fn; r['dl_w'], r['dl_h'] = im.size; r['url_downloaded'] = u; return None
        except Exception as e: err = repr(e)[:120]
    return err
done = json.load(open(P)) if os.path.exists(P) else {}
titles = []
for f in sys.argv[1:]:
    for l in open(f, encoding='utf-8'):
        l = l.rstrip('\n')
        if l.strip() and not l.startswith('#'): titles.append(l.split('\t')[0].strip())
for t in titles:
    r = done.get(t)
    if not r or r.get('fail'):
        try: r = meta(t); print('meta', t, '|', r['license'], '|', (r['author'] or '')[:30], '|', r['original_w'], r['original_h'], flush=True)
        except Exception as e: r = {'title': t, 'fail': repr(e)[:160]}; print('FAIL meta', t, repr(e)[:100], flush=True)
        done[t] = r
        json.dump(done, open(P + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(P + '.tmp', P)
    if r.get('fail') or not r.get('license_in_policy') or r.get('local') or r.get('thumb_fail'): continue
    e = thumb(r)
    if e: r['thumb_fail'] = e; print('FAIL thumb', t, e, flush=True)
    else: print('  img', t, r['dl_w'], r['dl_h'], flush=True)
    json.dump(done, open(P + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(P + '.tmp', P)
print('DONE', len(done), 'meta fail', sum(1 for v in done.values() if v.get('fail')), 'thumb fail', sum(1 for v in done.values() if v.get('thumb_fail')), 'have', sum(1 for v in done.values() if v.get('local')))
