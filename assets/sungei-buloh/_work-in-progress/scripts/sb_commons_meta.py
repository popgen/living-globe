"""Read the real licence, author, date, description and original URL from each Commons file page (through the shared limiter)."""
import sys, json, os, re, html, urllib.parse
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
D = '/home/claude/packs/sungei-buloh/work/data/'
P = D + 'commons.json'
def strip(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
def ok_lic(s):
    t = s.lower().replace('-', ' ')
    if 'nc' in t.split() or 'nd' in t.split(): return False
    return t.startswith('cc0') or t.startswith('cc by') or 'public domain' in t or t.startswith('pd') or t.startswith('cc zero')
done = json.load(open(P)) if os.path.exists(P) else {}
titles = [l.rstrip('\n') for f in sys.argv[1:] for l in open(f, encoding='utf-8') if l.strip() and not l.startswith('#')]
for t in titles:
    tag = None
    if '\t' in t: t, tag = t.split('\t', 1)
    t = t.strip()
    if t in done and not done[t].get('fail'): continue
    page = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(t.replace(' ', '_'))
    try:
        h = wm_get(page, tries=3).decode('utf-8', 'replace').replace('&#95;', '_')
        m = re.search(r'<div class="fullMedia">.*?href="([^"]+)"', h, re.S) or re.search(r'href="((?:https:)?//upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"', h)
        orig = html.unescape(m.group(1)); orig = ('https:' + orig) if orig.startswith('//') else orig; orig = orig.split('?')[0]
        shorts = [strip(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', h, re.S)]
        links = [strip(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)</span>', h, re.S)]
        pairs = list(zip(shorts, links + [None] * len(shorts)))
        good = [p for p in pairs if ok_lic(p[0])]
        cc = [p for p in good if p[0].lower().startswith('cc')]
        pick = (cc or good or [(None, None)])[0]
        aut = re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S); dat = re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        des = re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S); attr = re.search(r'class="licensetpl_attr"[^>]*>(.*?)</span>', h, re.S)
        ow = oh = None; mm = re.search(r'(\d[\d,]*) × (\d[\d,]*) pixels, file size', h) or re.search(r'(\d[\d,]*) × (\d[\d,]*) pixels', h)
        if mm: ow, oh = int(mm.group(1).replace(',', '')), int(mm.group(2).replace(',', ''))
        cats = [html.unescape(urllib.parse.unquote(c)).replace('_', ' ') for c in re.findall(r'<a href="/wiki/Category:([^"#]+)"', h.split('id="catlinks"')[-1])] if 'id="catlinks"' in h else []
        coord = re.search(r'class="geo"[^>]*>([-\d.]+);\s*([-\d.]+)<', h) or re.search(r'params=([-\d.]+)_N_([-\d.]+)_E', h)
        done[t] = {'title': t, 'tag': tag, 'source_page': page, 'url_original': orig, 'original_w': ow, 'original_h': oh,
            'license': pick[0], 'license_url': pick[1], 'all_licenses': shorts, 'license_in_policy': bool(pick[0]),
            'author': strip(aut.group(1)) if aut else None, 'attribution_requested': strip(attr.group(1)) if attr else None,
            'date': strip(dat.group(1))[:60] if dat else None, 'commons_description': strip(des.group(1))[:500] if des else None,
            'categories': cats[:25], 'coords': [float(coord.group(1)), float(coord.group(2))] if coord else None}
        print('meta', t, '|', done[t]['license'], shorts, '|', (done[t]['author'] or '')[:40], '|', ow, oh, flush=True)
    except Exception as e:
        done[t] = {'title': t, 'tag': tag, 'fail': repr(e)[:160]}
        print('FAIL', t, repr(e)[:120], flush=True)
    json.dump(done, open(P + '.tmp', 'w'), indent=1, ensure_ascii=False); os.replace(P + '.tmp', P)
print('DONE', len(done), 'fail', sum(1 for v in done.values() if v.get('fail')))
