"""Fetch a given list of Commons category pages (first page only), in the order given. Resumable via commons/cats.json."""
import sys, json, os, importlib.util, urllib.parse
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import wm_get
W = '/home/claude/packs/plitvice-lakes/work/'
spec = importlib.util.spec_from_file_location('cc', W + 'scripts/commons_parse.py'); cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
CJ = W + 'commons/cats.json'
for cat in sys.argv[1:]:
    cats = json.load(open(CJ))
    key = 'Category:' + cat
    if key in cats: continue
    try:
        h = wm_get('https://commons.wikimedia.org/wiki/' + urllib.parse.quote(key, safe=':/,()'), tries=3).decode('utf-8', 'replace')
        subs, files, nxt = cc.parse(h)
    except Exception as e:
        print('FAIL', cat, repr(e)[:100], flush=True); continue
    cats = json.load(open(CJ)); cats[key] = {'files': files, 'subcats': subs, 'pages': 1, 'depth': 2, 'more': bool(nxt)}
    json.dump(cats, open(CJ, 'w'), indent=1, ensure_ascii=False)
    print(cat, len(files), 'files', [s['cat'] for s in subs], 'more' if nxt else '', flush=True)
print('DONE')
