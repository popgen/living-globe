import json,urllib.request,urllib.parse,time
UA={'User-Agent':'living-globe-research/0.1 (asset pack; github.com/popgen/living-globe)'}
def api(**p):
    p.update(format='json',action='query')
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except Exception as e: time.sleep(4+5*k)
    raise RuntimeError(u)
def sub(cat):
    j=api(list='categorymembers',cmtitle='Category:'+cat,cmtype='subcat',cmlimit=200); time.sleep(.6)
    return [m['title'][9:] for m in j['query']['categorymembers']]
def count(cat):
    j=api(prop='categoryinfo',titles='Category:'+cat); time.sleep(.4)
    p=list(j['query']['pages'].values())[0].get('categoryinfo',{})
    return p.get('files',0),p.get('subcats',0)
top=sub('Machu Picchu')
for c in top:
    f,s=count(c); print(f'{c} | files {f} subcats {s}')
    if s and f+s<400:
        for c2 in sub(c):
            f2,s2=count(c2); print(f'    {c2} | {f2} / {s2}')
