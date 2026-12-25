import sys,re,html,json,urllib.parse,os
sys.path.insert(0,'/home/claude/packkit')
from ratelimit import wm_get
out=json.load(open('cats.json')) if os.path.exists('cats.json') else {}
for cat in sys.argv[1:]:
    if cat in out: continue
    try:
        h=wm_get('https://commons.wikimedia.org/wiki/Category:'+urllib.parse.quote(cat),tries=1).decode('utf-8','replace')
    except Exception as e:
        print(cat,'ERR',repr(e)[:100],flush=True); out[cat]={'error':repr(e)[:100]}; json.dump(out,open('cats.json','w'),indent=1); continue
    files=[]
    for box in re.findall(r'<li class="gallerybox".*?</li>',h,re.S):
        m=re.search(r'href="/wiki/File:([^"]+)"',box); d=re.search(r'([\d,]+) × ([\d,]+); ([\d.,]+ [KM]B)',box)
        if m: files.append({'title':html.unescape(urllib.parse.unquote(m.group(1))).replace('_',' '),'w':int(d.group(1).replace(',','')) if d else None,'h':int(d.group(2).replace(',','')) if d else None,'bytes':d.group(3) if d else None})
    sub=re.search(r'id="mw-subcategories".*?(?=id="mw-category-media"|$)',h,re.S)
    subs=sorted({html.unescape(urllib.parse.unquote(s)).replace('_',' ') for s in re.findall(r'href="/wiki/Category:([^"]+)"',sub.group(0))}) if sub else []
    nxt=bool(re.search(r'filefrom=',h))
    out[cat]={'files':files,'subcats':subs,'more_pages':nxt}
    json.dump(out,open('cats.json','w'),indent=1,ensure_ascii=False)
    print(cat,'files',len(files),'subcats',subs,'more' if nxt else '',flush=True)
