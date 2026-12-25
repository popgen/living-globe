"""Background removal for the chosen candidates. One rembg batch (at most 50 images) per hold of the shared CPU lock; the model is loaded only while the lock is held."""
import sys,json,os,gc
sys.path.insert(0,'/home/claude/packkit'); sys.path.insert(0,'/home/claude/packs/half-moon-island/work/scripts')
from ratelimit import heavy_cpu
from picks import CUT
import numpy as np
from PIL import Image
from scipy import ndimage
W='/home/claude/packs/half-moon-island/work/'; OUT=W+'data/cuts.json'
res=json.load(open(OUT)) if os.path.exists(OUT) else {}
order=['chinstrap-penguin','gentoo-penguin','antarctic-fur-seal','weddell-seal','southern-elephant-seal','brown-skua','kelp-gull','antarctic-tern','snowy-sheathbill','wilsons-storm-petrel','imperial-shag','humpback-whale','macaroni-penguin']
order+= [s for s in CUT if s not in order]
only=sys.argv[1:]
jobs=[(s,i) for s in order if (not only or s in only) for i in CUT[s] if f'{s}/{i}' not in res]
print(len(jobs),'jobs',flush=True)
def one(sess,slug,i):
    from rembg import remove
    im=Image.open(f'{W}large/{slug}/{i:03d}.jpg').convert('RGB'); cut=remove(im,session=sess); arr=np.array(cut); a=arr[:,:,3]>128
    frac=float(a.mean())
    if a.sum()<200: return {'fail':'empty','frac':frac}
    lab,n=ndimage.label(a); sizes=ndimage.sum(a,lab,range(1,n+1)); k=int(np.argmax(sizes)); keep=lab==k+1
    keep=ndimage.binary_dilation(keep,iterations=2)   # keep the soft edge of the main component
    ys,xs=np.where(keep); H,Wd=a.shape; touch=int(sum([xs.min()<=2,ys.min()<=2,xs.max()>=Wd-3,ys.max()>=H-3]))
    arr[:,:,3]=np.where(keep,arr[:,:,3],0); box=(int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1)
    c=Image.fromarray(arr).crop(box); os.makedirs(f'{W}cut/{slug}',exist_ok=True); c.save(f'{W}cut/{slug}/{i:03d}.png')
    return {'w':c.width,'h':c.height,'frac':round(frac,4),'main_share':round(float(sizes.max()/a.sum()),3),'touch':touch,'box':box,'src_w':Wd,'src_h':H}
B=60
for s in range(0,len(jobs),B):
    with heavy_cpu():
        from rembg import new_session
        sess=new_session('isnet-general-use')
        for slug,i in jobs[s:s+B]:
            try: res[f'{slug}/{i}']=one(sess,slug,i)
            except Exception as e: res[f'{slug}/{i}']={'fail':repr(e)[:100]}
        del sess; gc.collect()
    json.dump(res,open(OUT,'w'),indent=0)
    print('batch',s//B+1,'done',min(s+B,len(jobs)),flush=True)
print('DONE')
