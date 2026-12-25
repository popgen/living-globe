#!/usr/bin/env python3
"""Fetch Commons category pages (ordinary wiki pages, via the shared rate limiter) and list file titles + sizes + subcategories."""
import sys, re, os, html, json, urllib.parse
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
OUT = '/home/claude/packs/boulders-beach/work/commons/cat'
res = {}
for cat in sys.argv[1:]:
    fn = f'{OUT}/{re.sub(r"[^A-Za-z0-9_]+", "_", cat)}.html'
    if os.path.exists(fn): h = open(fn, encoding='utf-8').read()
    else:
        try:
            h = wm_get('https://commons.wikimedia.org/wiki/Category:' + urllib.parse.quote(cat.replace(' ', '_')), tries=1).decode('utf-8', 'replace')
        except Exception as e:
            print('FAIL', cat, repr(e)[:100]); continue
        open(fn, 'w', encoding='utf-8').write(h)
    h = h.replace('&#95;', '_')
    subs = [html.unescape(x) for x in re.findall(r'<a href="/wiki/Category:[^"]+" title="Category:([^"]+)">', h.split('id="mw-subcategories"')[1].split('id="mw-category-media"')[0])] if 'id="mw-subcategories"' in h else []
    media = h.split('id="mw-category-media"')[1] if 'id="mw-category-media"' in h else ''
    files = []
    for m in re.finditer(r'<li class="gallerybox".*?</li>', media, re.S):
        b = m.group(0)
        t = re.search(r'href="/wiki/File:([^"]+)"', b)
        sz = re.search(r'([\d,]+) × ([\d,]+)', b)
        if t: files.append((html.unescape(urllib.parse.unquote(t.group(1))).replace('_', ' '), int(sz.group(1).replace(',', '')) if sz else None, int(sz.group(2).replace(',', '')) if sz else None))
    nxt = 'next page' in media
    res[cat] = {'subcategories': sorted(set(subs)), 'files': files, 'more': nxt}
    print(f'## {cat}: {len(files)} files, subcats {sorted(set(subs))}, more={nxt}')
    for t, w, hh in files: print(f'  {w}x{hh} | {t}')
json.dump(res, open(f'{OUT}/_last.json', 'w'), indent=1, ensure_ascii=False)
