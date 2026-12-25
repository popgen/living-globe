"""Fetch each chosen Wikimedia Commons file page (through the shared rate limiter) and parse licence, author, date, description.
Input: work/commons/titles.json  [{"title": "...jpg", "folder": "features/predator-fence", "topic": "...", "location": null}]
Output: work/data/commons.json keyed by title."""
import sys, re, html, urllib.parse
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from ratelimit import wm_get


def strip(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()


T = json.load(open(WORK + 'commons/titles.json'))
done = load('commons.json', {})
MAXN = int(os.environ.get('MAXN', 999)); nnew = 0
for r in T:
    t = r['title']
    if nnew >= MAXN: break
    if not (t in done and (done[t].get('licenses_all') or done[t].get('fail'))): nnew += 1
    if t in done and done[t].get('fail') and done[t].get('meta_tries', 0) >= 2: continue
    if t in done and done[t].get('licenses_all') and done[t].get('original_w') and not done[t].get('fail') and not os.environ.get('REPARSE'):
        done[t].update({k: r[k] for k in ('folder', 'topic', 'location') if k in r}); continue
    page = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(t.replace(' ', '_'))
    try:
        import hashlib
        cache = WORK + 'commons/html/' + hashlib.md5(t.encode()).hexdigest()[:16] + '.html'
        os.makedirs(WORK + 'commons/html', exist_ok=True)
        if os.path.exists(cache): raw = open(cache, 'rb').read()
        else:
            raw = wm_get(page, tries=3); open(cache, 'wb').write(raw)
        h = raw.decode('utf-8', 'replace').replace('&#95;', '_')
        m = re.search(r'<div class="fullMedia">.*?href="([^"]+)"', h, re.S) or re.search(r'href="((?:https:)?//upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"', h)
        orig = html.unescape(m.group(1)); orig = ('https:' + orig) if orig.startswith('//') else orig
        orig = orig.split('?')[0]
        lics = [strip(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', h, re.S)]
        links = [strip(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)</span>', h, re.S)]
        attr = re.search(r'class="licensetpl_attr"[^>]*>(.*?)</span>', h, re.S)
        aut = re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        dat = re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        des = re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        ow = oh = None; mm = re.search(r'\(([\d,]+) × ([\d,]+) pixels, file size', h)
        if mm: ow, oh = int(mm.group(1).replace(',', '')), int(mm.group(2).replace(',', ''))
        cats = sorted(set(html.unescape(c).replace('_', ' ') for c in re.findall(r'href="/wiki/Category:([^"#?]+)"', h)))
        coords = re.search(r'geohack[^"]*params=([-\d.]+)_([NS])_([-\d.]+)_([EW])', h)
        done[t] = dict(r, title=t, source_page=page, url_original=orig, original_w=ow, original_h=oh,
                       licenses_all=lics, license_links_all=links,
                       attribution_requested=strip(attr.group(1)) if attr else None,
                       author=strip(aut.group(1)) if aut else None, date=strip(dat.group(1))[:60] if dat else None,
                       commons_description=strip(des.group(1))[:500] if des else None, categories=cats[:25],
                       camera_coords=({'lat': float(coords.group(1)) * (-1 if coords.group(2) == 'S' else 1), 'lng': float(coords.group(3)) * (-1 if coords.group(4) == 'W' else 1)} if coords else None))
        print('meta', t[:70], '|', lics, '|', (done[t]['author'] or '')[:40], flush=True)
    except Exception as e:
        done[t] = dict(r, title=t, fail=repr(e)[:160], meta_tries=(done.get(t) or {}).get('meta_tries', 0) + 1)
        print('FAIL', t, repr(e)[:120], flush=True)
    save('commons.json', done)
print('DONE')
