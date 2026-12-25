"""List the files in Wikimedia Commons categories by reading the category pages (HTML, through the shared rate limiter; the API is not reachable).
Usage: zealandia_commons_cat.py "Category name" ...   -> work/data/commons_cats.json {category: {files: [{title, w, h}], subcats: [...]}}"""
import sys, re, html, urllib.parse, hashlib
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from ratelimit import wm_get
out = load('commons_cats.json', {})
os.makedirs(WORK + 'commons/html', exist_ok=True)
for cat in sys.argv[1:]:
    if cat in out: print('have', cat, len(out[cat]['files'])); continue
    url = 'https://commons.wikimedia.org/wiki/Category:' + urllib.parse.quote(cat.replace(' ', '_'))
    files = []; subcats = []; pages = 0
    while url and pages < 4:
        try: h = wm_get(url, tries=3).decode('utf-8', 'replace')
        except Exception as e: print('FAIL', cat, repr(e)[:100]); break
        pages += 1
        open(WORK + 'commons/html/cat_' + hashlib.md5((cat + str(pages)).encode()).hexdigest()[:10] + '.html', 'w').write(h)
        for m in re.finditer(r'<li class="gallerybox".*?</li>', h, re.S):
            b = m.group(0)
            t = re.search(r'href="/wiki/File:([^"]+)"', b)
            if not t: continue
            title = html.unescape(urllib.parse.unquote(t.group(1))).replace('_', ' ')
            d = re.search(r'([\d,]+) × ([\d,]+)', b)
            files.append({'title': title, 'w': int(d.group(1).replace(',', '')) if d else None, 'h': int(d.group(2).replace(',', '')) if d else None})
        sub = re.search(r'id="mw-subcategories".*?(?=id="mw-category-media"|$)', h, re.S)
        if sub: subcats += [html.unescape(urllib.parse.unquote(x)).replace('_', ' ') for x in re.findall(r'href="/wiki/Category:([^"#?]+)"', sub.group(0))]
        nxt = re.search(r'<a href="(/w/index\.php\?title=Category:[^"]*filefrom=[^"]*)"[^>]*>next page</a>', h)
        url = ('https://commons.wikimedia.org' + html.unescape(nxt.group(1))) if nxt else None
    out[cat] = {'files': files, 'subcats': sorted(set(subcats))}
    save('commons_cats.json', out)
    print(cat, len(files), 'files; subcats:', sorted(set(subcats)), flush=True)
