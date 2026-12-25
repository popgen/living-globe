import json,urllib.request,time,io,os,sys
import numpy as np
from PIL import Image
from rembg import remove,new_session
from scipy import ndimage
UA={'User-Agent':'living-globe-research/0.1'}
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
def fetch(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
SP={'anhinga':5063,'purple-gallinule':519,'cormorant':1454382,'great-blue-heron':4956,'great-egret':144455,'green-heron':5020,'black-vulture':4765,'swallow-tailed-kite':5301,'white-ibis':3751,'tricolored-heron':4938,'wood-stork':4742,'red-winged-blackbird':9744,'alligator':26159,'red-bellied-cooter':39824,'softshell-turtle':39566,'brown-anole':116461,'lubber-grasshopper':466003,'halloween-pennant':50147,'white-peacock':49761,'eastern-pondhawk':61495,'florida-gar':104251}
only=sys.argv[1:] 
sess=new_session('isnet-general-use')
la,lo=25.3823,-80.6094
meta={}
for name,tid in SP.items():
    if only and name not in only: continue
    os.makedirs(name,exist_ok=True)
    try:
        j=get(f"https://api.inaturalist.org/v1/observations?taxon_id={tid}&lat={la}&lng={lo}&radius=8&quality_grade=research&photos=true&photo_license=cc0,cc-by,cc-by-sa&order_by=votes&per_page=30&locale=en")
    except Exception as e:
        print(name,'ERR',e); continue
    time.sleep(1)
    cands=[]
    for o in j['results']:
        for p in o['photos'][:1]:
            if p.get('license_code') in ('cc0','cc-by','cc-by-sa') and 'open-data' in p['url']:
                cands.append((o,p))
    rows=[]
    for k,(o,p) in enumerate(cands[:18]):
        try:
            im=Image.open(io.BytesIO(fetch(p['url'].replace('/square.','/medium.')))).convert('RGB')
            out=remove(im,session=sess)
        except Exception as e:
            continue
        a=np.array(out)[:,:,3]>128
        frac=a.mean()
        if frac<0.03 or frac>0.7: continue
        lab,n=ndimage.label(a)
        if n==0: continue
        sizes=ndimage.sum(a,lab,range(1,n+1)); big=sizes.max()/a.sum()
        ys,xs=np.where(lab==(1+int(np.argmax(sizes))))
        h,w=a.shape; touch=sum([xs.min()<=2,ys.min()<=2,xs.max()>=w-3,ys.max()>=h-3])
        score=big-0.35*touch-abs(frac-0.25)
        # crop to the largest component only
        keep=(lab==(1+int(np.argmax(sizes))))
        arr=np.array(out); arr[:,:,3]=np.where(keep,arr[:,:,3],0)
        crop=Image.fromarray(arr).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
        fn=f"{name}/{k:02d}.png"; crop.save(fn)
        rows.append({'file':fn,'score':round(float(score),3),'touch':int(touch),'frac':round(float(frac),3),'photo_id':p['id'],'license':p['license_code'],'attribution':p['attribution'],'obs':o['uri'],'common':(o.get('taxon') or {}).get('preferred_common_name'),'sci':(o.get('taxon') or {}).get('name'),'taxon_id':tid})
    rows.sort(key=lambda r:-r['score'])
    meta[name]=rows
    print(name,len(cands),'->',len(rows),[ (r['file'][-6:-4],r['score'],r['touch']) for r in rows[:6]],flush=True)
    json.dump(meta,open('meta.json' if not only else 'meta_part.json','w'),indent=1)
