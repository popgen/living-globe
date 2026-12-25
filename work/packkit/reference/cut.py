import json,os,numpy as np
from PIL import Image
from rembg import remove,new_session
from scipy import ndimage
h=json.load(open('harvest.json')); sess=new_session('isnet-general-use'); P='/home/claude/mp-pack/pack/'; out={}
os.makedirs('cutouts',exist_ok=True)
for slug,v in h.items():
    if not v.get('folder','').startswith('wildlife'): continue
    rows=[]
    for i,p in enumerate(v['photos']):
        try:
            im=Image.open(P+p['file']).convert('RGB'); cut=remove(im,session=sess); arr=np.array(cut); a=arr[:,:,3]>128
            frac=a.mean()
            if frac<0.02 or frac>0.75: continue
            lab,n=ndimage.label(a); sizes=ndimage.sum(a,lab,range(1,n+1)); k=int(np.argmax(sizes)); keep=lab==k+1
            ys,xs=np.where(keep); H,W=a.shape; touch=sum([xs.min()<=2,ys.min()<=2,xs.max()>=W-3,ys.max()>=H-3])
            arr[:,:,3]=np.where(keep,arr[:,:,3],0); c=Image.fromarray(arr).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
            score=float(sizes.max()/a.sum())-0.35*touch-abs(frac-0.25)+(0.05 if p['size']=='large' else 0)
            fn=f'cutouts/{slug}-{i+1}.png'; c.save(fn); rows.append({'png':fn,'src':p['file'],'score':round(score,3),'touch':int(touch),'w':c.width,'h':c.height,'photo_index':i})
        except Exception as e: pass
    rows.sort(key=lambda r:-r['score']); out[slug]=rows; print(slug,[(r['photo_index']+1,r['score'],r['touch'],r['w']) for r in rows],flush=True)
    json.dump(out,open('cutouts.json','w'),indent=1)
print('DONE')
