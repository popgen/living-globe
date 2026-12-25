"""Step 3: Wikimedia Commons site photos. For each title: file page -> real licence/author/date/description; if in policy, one thumbnail download."""
import sys, json, os, re, io, html, urllib.parse, time
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
from commons_list import C
W = '/home/claude/packs/anhinga-trail/work'; OUT = W + '/site'
P = W + '/commons.json'; done = json.load(open(P)) if os.path.exists(P) else {}
MAXFAIL = int(sys.argv[1]) if len(sys.argv) > 1 else 1   # a title is retried on later runs until it has failed this many times
def strip(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', s or '', flags=re.S)))).strip()
def policy(short):
    s = (short or '').strip(); u = s.upper()
    if 'NC' in u.replace('-', ' ').split() or 'ND' in u.replace('-', ' ').split(): return None
    if u.startswith('CC0') or 'CC0' in u: return 0
    if u.startswith('PUBLIC DOMAIN') or u in ('PD', 'PDM') or u.startswith('PD-') or 'PUBLIC DOMAIN' in u: return 0
    if re.match(r'CC BY \d', s) or s == 'CC BY': return 1
    if re.match(r'CC BY-SA \d', s) or s == 'CC BY-SA': return 2
    return None
# round-robin order so that every folder gets coverage early
rows = []
mx = max(len(t) for _, _, t in C)
for i in range(mx):
    for folder, topic, titles in C:
        if i < len(titles): rows.append((folder, topic, titles[i], i + 1))
for folder, topic, t, n in rows:
    r = done.get(t)
    if r and (r.get('file_ok') or r.get('skip') or r.get('fails', 0) >= MAXFAIL): continue
    base = folder.split('/')[-1]; fn = f'{folder}/{base}-{n:02d}.jpg'
    if not r or not r.get('meta_ok'):
        page = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(t.replace(' ', '_'))
        try:
            h = wm_get(page, tries=2).decode('utf-8', 'replace').replace('&#95;', '_')
        except Exception as e:
            done[t] = {'title': t, 'folder': folder, 'topic': topic, 'fails': (r or {}).get('fails', 0) + 1, 'last_error': 'page fetch failed: ' + repr(e)[:80]}; print('FAIL page', t, repr(e)[:80], flush=True)
            json.dump(done, open(P, 'w'), indent=1, ensure_ascii=False); continue
        m = re.search(r'<div class="fullMedia">.*?href="([^"]+)"', h, re.S) or re.search(r'href="((?:https:)?//upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"', h)
        orig = html.unescape(m.group(1)) if m else None
        if orig and orig.startswith('//'): orig = 'https:' + orig
        if orig: orig = orig.split('?')[0]
        shorts = [strip(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', h, re.S)]
        links = [strip(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)</span>', h, re.S)]
        attrs = [strip(x) for x in re.findall(r'class="licensetpl_attr"[^>]*>(.*?)</span>', h, re.S)]
        best = None
        for i, s in enumerate(shorts):
            pr = policy(s)
            if pr is None: continue
            if best is None or pr < best[0]: best = (pr, s, links[i] if i < len(links) else None)
        aut = re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S); dat = re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        des = re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S); src = re.search(r'id="fileinfotpl_src".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        ow = oh = None
        mm = re.search(r'Original file.{0,40}?\((\d[\d,]*) × (\d[\d,]*) pixels', h, re.S)
        if mm: ow, oh = int(mm.group(1).replace(',', '')), int(mm.group(2).replace(',', ''))
        else:
            al = [(int(a.replace(',', '')), int(b.replace(',', ''))) for a, b in re.findall(r'(\d[\d,]*) × (\d[\d,]*) pixels', h)]
            if al: ow, oh = max(al)
        geo = re.search(r'data-lat="([-\d.]+)"\s+data-lon="([-\d.]+)"', h) or re.search(r'"lat":([-\d.]+),"lon":([-\d.]+)', h)
        r = {'title': t, 'file': fn, 'folder': folder, 'topic': topic, 'source_page': page, 'url_original': orig, 'original_w': ow, 'original_h': oh,
             'licences_on_page': shorts, 'license': best[1] if best else None, 'license_url': best[2] if best else None,
             'author': strip(aut.group(1))[:300] if aut else None, 'attribution_requested': attrs[0][:300] if attrs else None,
             'date': strip(dat.group(1))[:60] if dat else None, 'commons_description': strip(des.group(1))[:600] if des else None, 'commons_source': strip(src.group(1))[:200] if src else None,
             'lat': float(geo.group(1)) if geo else None, 'lng': float(geo.group(2)) if geo else None, 'meta_ok': True}
        if not best: r['skip'] = 'licence not in policy: ' + '; '.join(shorts)[:120]
        if not orig or not ow: r['skip'] = 'no original url or size'
        done[t] = r; json.dump(done, open(P, 'w'), indent=1, ensure_ascii=False)
        print('meta', fn, r['license'], '|', (r['author'] or '')[:40], '| SKIP ' + r['skip'] if r.get('skip') else '', flush=True)
        if r.get('skip'): continue
    pre = 'https://upload.wikimedia.org/wikipedia/commons/'; o = r['url_original']
    if not o.startswith(pre): r['skip'] = 'unexpected original url'; json.dump(done, open(P, 'w'), indent=1, ensure_ascii=False); continue
    path = o[len(pre):]; name = path.split('/')[-1]; ow, oh = r['original_w'], r['original_h']
    want = 1280 if ow >= oh * 0.95 else 960
    if ow <= want: want = 960 if ow > 960 else None
    if want is None:
        r['skip'] = 'original too small for a standard thumbnail'; json.dump(done, open(P, 'w'), indent=1, ensure_ascii=False); print('SKIP small', t, flush=True); continue
    u = f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{path}/{want}px-{name}'
    try:
        raw = wm_get(u, tries=2)
        im = Image.open(io.BytesIO(raw)).convert('RGB'); im.thumbnail((1400, 1400)); os.makedirs(os.path.dirname(f'{OUT}/{fn}'), exist_ok=True)
        im.save(f'{OUT}/{fn}', quality=80, optimize=True); r['w'], r['h'] = im.size; r['url_downloaded'] = u; r['file_ok'] = True
        print('ok', fn, im.size, flush=True)
    except Exception as e:
        r['fails'] = r.get('fails', 0) + 1; r['last_error'] = 'thumbnail download failed: ' + repr(e)[:80]; print('FAIL img', t, repr(e)[:80], flush=True)
    json.dump(done, open(P, 'w'), indent=1, ensure_ascii=False)
print('DONE', flush=True)
