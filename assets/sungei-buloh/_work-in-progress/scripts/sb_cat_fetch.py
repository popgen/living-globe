"""Fetch a Commons category page (ordinary wiki page, not the API) through the shared limiter and list subcategories and files."""
import sys, re, html, urllib.parse, os
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
OUT = '/home/claude/packs/sungei-buloh/work/commons/cats/'
os.makedirs(OUT, exist_ok=True)
for cat in sys.argv[1:]:
    fn = OUT + re.sub(r'[^A-Za-z0-9_.-]', '_', cat) + '.html'
    if not os.path.exists(fn):
        try:
            h = wm_get('https://commons.wikimedia.org/wiki/Category:' + urllib.parse.quote(cat.replace(' ', '_')), tries=2)
        except Exception as e:
            print('FAIL', cat, repr(e)[:100]); continue
        open(fn, 'wb').write(h)
    h = open(fn, encoding='utf-8', errors='replace').read()
    subs = re.findall(r'<a href="/wiki/Category:([^"]+)"[^>]*>([^<]+)</a>[^<]*(?:<span[^>]*>[^<]*</span>)?', h.split('id="mw-subcategories"')[1].split('id="mw-category-media"')[0]) if 'id="mw-subcategories"' in h else []
    files = re.findall(r'class="galleryfilename[^"]*"[^>]*title="File:([^"]+)"', h)
    if not files: files = re.findall(r'href="/wiki/File:([^"]+)" class="galleryfilename', h)
    nxt = 'filefrom=' in h
    print(f'## {cat}: {len(subs)} subcats, {len(files)} files, more={nxt}')
    for s in subs: print('  SUB', html.unescape(urllib.parse.unquote(s[0])))
    for f in files: print('  ', html.unescape(f))
