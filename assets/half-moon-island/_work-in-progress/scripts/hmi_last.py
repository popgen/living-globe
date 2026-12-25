"""One hold of the CPU lock for the last background-removal jobs: final cutouts that need a custom crop or a finer re-cut (picks.RECUT),
and cutouts from Wikimedia Commons photos taken on the island (picks.WMCUT: download index, slug, pose, faces, crop box in the downloaded image)."""
import sys,json,os,gc
sys.path.insert(0,'/home/claude/packkit'); sys.path.insert(0,'/home/claude/packs/half-moon-island/work/scripts')
from ratelimit import inat_photo,heavy_cpu
import picks
from picks import FINAL
import numpy as np
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS=None
W='/home/claude/packs/half-moon-island/work/'; C=json.load(open(W+'data/cands.json')); A=json.load(open(W+'data/cuts.json'))
OUT=W+'data/final_cuts.json'
def finish(rgba,slug,pose):
    arr=np.array(rgba); a=arr[:,:,3]>100; lab,n=ndimage.label(a)
    if n==0: return None
    sizes=ndimage.sum(a,lab,range(1,n+1)); keep=ndimage.binary_dilation(lab==int(np.argmax(sizes))+1,iterations=2)
    arr[:,:,3]=np.where(keep,arr[:,:,3],0); ys,xs=np.where(arr[:,:,3]>8)
    c=Image.fromarray(arr).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); full=c.size
    c.thumbnail((640,640),Image.LANCZOS); c.save(f'{W}final/{slug}-cutout-{pose}.png')
    return {'w':c.width,'h':c.height,'full_w':full[0],'full_h':full[1]}
jobs=[]
RECUT=set(getattr(picks,'RECUT',[]))
for slug,ps in FINAL.items():
    for p in ps:
        crop=p[3] if len(p)>3 else None
        if not crop and f'{slug}/{p[1]}' not in RECUT: continue
        i=p[0]; a=A[f'{slug}/{i}']; fn=f'{W}orig/{slug}/{i:03d}.jpg'
        if not os.path.exists(fn):
            os.makedirs(os.path.dirname(fn),exist_ok=True); open(fn,'wb').write(inat_photo(C[slug]['cands'][i]['url_original']))
        im=Image.open(fn).convert('RGB'); s=im.width/a['src_w']; box=crop or a['box']; m=max(12,int(0.10*max(box[2]-box[0],box[3]-box[1])))
        bx=(max(0,box[0]-m),max(0,box[1]-m),min(a['src_w'],box[2]+m),min(a['src_h'],box[3]+m)); ob=tuple(int(round(v*s)) for v in bx)
        c=im.crop((ob[0],ob[1],min(im.width,ob[2]),min(im.height,ob[3])))
        jobs.append((slug,p[1],c,{'idx':i,'pose':p[1],'faces':p[2],'mode':'recut','crop':crop}))
D=json.load(open(W+'data/commons_dl.json')); byidx={int(v['raw'].split('/')[-1][:3]):v for t,v in D.items() if v.get('ok')}
for n,slug,pose,faces,crop in getattr(picks,'WMCUT',[]):
    im=Image.open(W+byidx[n]['raw']).convert('RGB'); jobs.append((slug,pose,im.crop(crop),{'commons_index':n,'pose':pose,'faces':faces,'mode':'commons','crop':crop}))
print(len(jobs),'jobs',flush=True)
with heavy_cpu():
    from rembg import new_session,remove
    sess=new_session('isnet-general-use'); F=json.load(open(OUT)) if os.path.exists(OUT) else {}
    for slug,pose,c,meta in jobs[:60]:
        if max(c.size)>1400: c.thumbnail((1400,1400),Image.LANCZOS)
        try: r=finish(remove(c,session=sess),slug,pose)
        except Exception as e: r=None; print('ERR',slug,pose,repr(e)[:80])
        F[f'{slug}/{pose}']={**meta,**(r or {'fail':True})}; print(slug,pose,r,flush=True)
    del sess; gc.collect()
F2=json.load(open(OUT)) if os.path.exists(OUT) else {}; F2.update({k:v for k,v in F.items()}); json.dump(F2,open(OUT,'w'),indent=1)
print('DONE')
