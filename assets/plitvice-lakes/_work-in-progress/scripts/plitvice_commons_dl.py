"""For each chosen Commons file: fetch its file page (licence, author, date, description), then, if the licence is in policy,
download a standard-size thumbnail from thumb.wikimedia.org. Everything goes through the shared limiter (wm_get).
Reads commons/select.json (ordered [{title, topic}]); state in commons/dl.json. Resumable; re-run after editing select.json."""
import sys, json, os, io, re, html, hashlib, urllib.parse, time
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W = '/home/claude/packs/plitvice-lakes/work/commons/'
DJ = W + 'dl.json'
OK = re.compile(r'^(CC0|CC BY(-SA)? \d|Public domain|PD\b|No restrictions)', re.I)
def strip(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
def clean(s):
    s = s or ''
    while True:
        t = re.sub(r'\.mw-parser-output[^{}]*\{[^{}]*\}', '', s)
        if t == s: break
        s = t
    return re.sub(r'\s+', ' ', s).strip()

def meta(t):
    page = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(t.replace(' ', '_'))
    h = wm_get(page, tries=3).decode('utf-8', 'replace').replace('&#95;', '_')
    m = re.search(r'<div class="fullMedia">.*?href="([^"]+)"', h, re.S) or re.search(r'href="(https://upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"', h)
    orig = html.unescape(m.group(1)); orig = ('https:' + orig) if orig.startswith('//') else orig; orig = orig.split('?')[0]
    shorts = [strip(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', h, re.S)]
    links = [strip(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)</span>', h, re.S)]
    attrs = [strip(x) for x in re.findall(r'class="licensetpl_attr"[^>]*>(.*?)</span>', h, re.S)]
    aut = re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S); dat = re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
    des = re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
    mm = re.search(r'class="fileInfo"[^>]*>\s*\(?\s*([\d,]+)\s*×\s*([\d,]+) pixels', h) or re.search(r'Original file.{0,200}?([\d,]+) × ([\d,]+) pixels', h, re.S)
    pairs = list(zip(shorts, links + [None] * len(shorts)))
    good = [p for p in pairs if OK.match(p[0])]
    # prefer Creative Commons over public-domain marks when both are present; record the others
    good.sort(key=lambda p: 0 if p[0].upper().startswith('CC') else 1)
    return {'source_page': page, 'url_original': orig, 'original_w': int(mm.group(1).replace(',', '')) if mm else None, 'original_h': int(mm.group(2).replace(',', '')) if mm else None,
            'all_licenses': shorts, 'license': good[0][0] if good else None, 'license_url': good[0][1] if good else None,
            'license_note': ('Also offered under: ' + ', '.join(s for s in dict.fromkeys(shorts) if not good or s != good[0][0])) if len(set(shorts)) > 1 else None,
            'author': clean(strip(aut.group(1)))[:200] if aut else None, 'attribution_requested': attrs[0] if attrs else None,
            'date': strip(dat.group(1))[:60] if dat else None, 'commons_description': clean(strip(des.group(1)))[:500] if des else None}

def image(rec):
    pre = 'https://upload.wikimedia.org/wikipedia/commons/'; o = rec['url_original']
    if not o.startswith(pre): rec['err'] = 'unexpected original url'; return
    path = o[len(pre):]; name = path.split('/')[-1]; ow, oh = rec.get('original_w'), rec.get('original_h')
    if ow and oh and oh > ow * 1.15: widths = [960]
    elif ow and oh and ow > oh * 2.2: widths = [1920, 1280]
    else: widths = [1280, 960]
    widths = [w for w in widths if not ow or w < ow]
    if not widths: rec['err'] = 'original narrower than 960 px: no standard thumbnail'; return
    for w in widths:
        u = f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{path}/{w}px-{name}'
        try:
            raw = wm_get(u, tries=2)
            im = Image.open(io.BytesIO(raw)).convert('RGB'); im.thumbnail((1400, 1400), Image.LANCZOS)
            fn = 'img/' + hashlib.md5(name.encode()).hexdigest()[:12] + '.jpg'; im.save(W + fn, quality=80, optimize=True)
            rec.update({'ok': True, 'img': fn, 'w': im.width, 'h': im.height, 'url_downloaded': u, 'thumb_width': w}); rec.pop('err', None); return
        except Exception as e:
            rec['err'] = repr(e)[:100]

while True:
    sel = json.load(open(W + 'select.json')); dl = json.load(open(DJ)) if os.path.exists(DJ) else {}
    todo = [s for s in sel if s['title'] not in dl or (dl[s['title']].get('ok') and not dl[s['title']].get('source_page'))]
    new = [s for s in todo if s['title'] not in dl]
    if not todo: break
    s = (new or todo)[0]; t = s['title']        # new files first; then back-fill metadata for images downloaded earlier
    rec = dl.get(t) or {'title': t, 'topic': s['topic'], 'ok': False}
    try:
        rec.update(meta(t)); rec['meta_ok'] = True
    except Exception as e:
        rec['meta_ok'] = False; rec['err'] = 'file page: ' + repr(e)[:90]; rec['source_page'] = rec.get('source_page') or 'FAILED'
    if rec.get('meta_ok') and not rec.get('license'): rec['ok'] = False; rec['err'] = 'licence not in policy: ' + ', '.join(rec.get('all_licenses') or ['none found'])
    elif rec.get('meta_ok') and not rec.get('ok'): image(rec)
    dl = json.load(open(DJ)) if os.path.exists(DJ) else {}
    dl[t] = rec; json.dump(dl, open(DJ, 'w'), indent=1, ensure_ascii=False)
    print('ok ' if rec.get('ok') else 'FAIL', s['topic'], '|', t, '|', rec.get('license'), '|', (rec.get('author') or '')[:30], '|', rec.get('w'), rec.get('h'), rec.get('err', ''), flush=True)
print('DONE')
