"""Crawl Commons category pages (ordinary wiki pages, through the shared limiter) to list candidate file titles.
Writes work/commons/cats.json: {category: {'files': [{'title','w','h','bytes'}], 'subcats': [...]}}"""
import sys, re, html, urllib.parse, json, os
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
W = '/home/claude/packs/plitvice-lakes/work/commons/'
CJ = W + 'cats.json'
cats = json.load(open(CJ)) if os.path.exists(CJ) else {}
SKIP = re.compile(r'Maps|Signs|History|Monuments|Bjelopolje|Rastova|Crowds|Entrances|Videos|Paintings|Postcards|Stamps|Logos|Hotel|People|Homoljac|Jezerce|Mukinje|Korenica|Road|memorial|Culture|Buildings', re.I)
MAXPAGES = int(sys.argv[1]) if len(sys.argv) > 1 else 45

def parse(h):
    h = h.replace('&#95;', '_')
    subs = []
    for m in re.finditer(r'<div class="CategoryTreeItem">.*?<a href="/wiki/(Category:[^"]+)"[^>]*>([^<]+)</a>.*?<span[^>]*title="([^"]*)"', h, re.S):
        subs.append({'cat': html.unescape(urllib.parse.unquote(m.group(1))), 'info': html.unescape(m.group(3))})
    files = []
    for m in re.finditer(r'<li class="gallerybox".*?</li>', h, re.S):
        b = m.group(0)
        t = re.search(r'href="/wiki/File:([^"]+)"', b)
        if not t: continue
        title = html.unescape(urllib.parse.unquote(t.group(1))).replace('_', ' ')
        d = re.search(r'([\d,]+) × ([\d,]+); ([\d.,]+) (KB|MB|bytes)', b)
        files.append({'title': title, 'w': int(d.group(1).replace(',', '')) if d else None, 'h': int(d.group(2).replace(',', '')) if d else None,
                      'size': (d.group(3) + ' ' + d.group(4)) if d else None})
    nxt = re.search(r'href="(/w/index\.php\?title=[^"]*?filefrom=[^"]*)"[^>]*>next page', h)
    return subs, files, html.unescape(nxt.group(1)) if nxt else None

def fetch_cat(cat):
    url = 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(cat.replace(' ', '_'), safe=':/,()')
    files = []; subs = []; pages = 0
    while url and pages < 2:
        h = wm_get(url, tries=3).decode('utf-8', 'replace'); pages += 1
        s, f, nxt = parse(h)
        if pages == 1: subs = s
        files += f
        url = ('https://commons.wikimedia.org' + nxt) if nxt else None
    return {'files': files, 'subcats': subs, 'pages': pages}

queue = [('Category:Plitvice_Lakes_National_Park', 0)]
n = 0
while queue and n < MAXPAGES:
    cat, depth = queue.pop(0)
    if cat in cats:
        r = cats[cat]
    else:
        try:
            r = fetch_cat(cat); n += r['pages']
        except Exception as e:
            print('FAIL', cat, repr(e)[:100], flush=True); continue
        r['depth'] = depth; cats[cat] = r
        json.dump(cats, open(CJ, 'w'), indent=1, ensure_ascii=False)
        print(depth, cat, len(r['files']), 'files', len(r['subcats']), 'subcats', flush=True)
    if depth < 2:
        for s in r['subcats']:
            if SKIP.search(s['cat']) or s['cat'] in cats or any(q[0] == s['cat'] for q in queue): continue
            queue.append((s['cat'], depth + 1))
print('DONE pages fetched', n, 'queue left', len(queue), [q[0] for q in queue])
