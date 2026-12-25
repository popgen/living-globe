"""Fetch the Commons file page of each kept photo and parse licence, author, date and description. Usage: commons_meta.py <index> [<index> ...] or 'keep' to use data/commons_keep.json"""
import sys,json,os,re,html,urllib.parse
sys.path.insert(0,'/home/claude/packkit')
from ratelimit import wm_get
W='/home/claude/packs/half-moon-island/work/'; D=json.load(open(W+'data/commons_dl.json')); OUT=W+'data/commons_meta.json'
M=json.load(open(OUT)) if os.path.exists(OUT) else {}
def strip(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<style.*?</style>','',s or '',flags=re.S)))).strip()
byidx={int(v['raw'].split('/')[-1][:3]):t for t,v in D.items() if v.get('ok')}
if sys.argv[1:]==['keep']: want=[int(k) for k in json.load(open(W+'data/commons_keep.json'))]
else: want=[int(x) for x in sys.argv[1:]]
for n in want:
    t=byidx.get(n)
    if not t or t in M: continue
    page='https://commons.wikimedia.org/wiki/File:'+urllib.parse.quote(t.replace(' ','_'))
    try:
        h=wm_get(page,tries=3).decode('utf-8','replace').replace('&#95;','_')
        m=re.search(r'<div class="fullMedia">.*?href="([^"]+)"',h,re.S) or re.search(r'href="(https://upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"',h)
        orig=html.unescape(m.group(1)) if m else None
        if orig and orig.startswith('//'): orig='https:'+orig
        lics=[strip(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>',h,re.S)]; licl=[strip(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)</span>',h,re.S)]
        aut=re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S); dat=re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S)
        des=re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S); attr=re.search(r'class="licensetpl_attr"[^>]*>(.*?)</span>',h,re.S)
        src=re.search(r'id="fileinfotpl_src".*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S)
        srcurl=re.search(r'href="(https?://[^"]+)"',src.group(1)) if src else None
        geo=re.search(r'data-lat="([-\d.]+)"[^>]*data-lon="([-\d.]+)"',h) or re.search(r'params=([-\d.]+)_([NS])_([-\d.]+)_([EW])',h)
        M[t]={'index':n,'title':t,'source_page':page,'url_original':orig.split('?')[0] if orig else None,'licenses':lics,'license_links':licl,
              'author':strip(aut.group(1)) if aut else None,'attribution_requested':strip(attr.group(1)) if attr else None,'date':strip(dat.group(1))[:80] if dat else None,
              'commons_description':strip(des.group(1))[:500] if des else None,'source_text':strip(src.group(1))[:200] if src else None,'source_link':html.unescape(srcurl.group(1)) if srcurl else None,
              'geo':geo.groups() if geo else None}
        print('meta',n,lics,'|',(M[t]['author'] or '')[:50],'|',M[t]['date'],flush=True)
    except Exception as e: print('FAIL',n,t,repr(e)[:120],flush=True)
    json.dump(M,open(OUT,'w'),indent=1,ensure_ascii=False)
print('DONE')
