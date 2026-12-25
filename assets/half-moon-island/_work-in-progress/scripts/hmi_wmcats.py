import sys,re,urllib.parse,html,json
sys.path.insert(0,'/home/claude/packkit')
from ratelimit import wm_get
out={}
for name in sys.argv[1:]:
    try:
        h=wm_get('https://commons.wikimedia.org/wiki/Category:'+urllib.parse.quote(name.replace(' ','_')),tries=1).decode('utf-8','replace').replace('&#95;','_')
        open('/home/claude/packs/half-moon-island/work/commons/Category_'+name.replace(' ','_')+'.html','w').write(h)
        fs=[]
        for m in re.finditer(r'<li class="gallerybox".*?</li>',h,re.S):
            b=m.group(0); t=re.search(r'class="galleryfilename[^"]*"[^>]*title="File:([^"]+)"',b); w=re.search(r'data-file-width="(\d+)"',b); hh=re.search(r'data-file-height="(\d+)"',b)
            if t: fs.append((html.unescape(t.group(1)),int(w.group(1)) if w else None,int(hh.group(1)) if hh else None))
        print('=====',name,len(fs),'files',flush=True)
        for f in fs[:40]: print('  ',f)
    except Exception as e: print('=====',name,'ERR',repr(e)[:80],flush=True)
