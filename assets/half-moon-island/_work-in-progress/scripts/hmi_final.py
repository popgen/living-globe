"""Final cutouts at up to 640 px from the full-resolution originals.
mode 'mask'  : reuse the candidate's alpha mask (made on the 1024 px image), enlarged onto the original. No background removal run.
mode 'recut' : run background removal again on a crop of the original around the animal (finer edges for animals that were small in the frame).
Usage: hmi_final.py mask|recut [slug ...]"""
import sys,json,os,io,gc
sys.path.insert(0,'/home/claude/packkit'); sys.path.insert(0,'/home/claude/packs/half-moon-island/work/scripts')
from ratelimit import inat_photo,heavy_cpu
from picks import FINAL
import numpy as np
from PIL import Image
from scipy import ndimage
Image.MAX_IMAGE_PIXELS=None
W='/home/claude/packs/half-moon-island/work/'; C=json.load(open(W+'data/cands.json')); A=json.load(open(W+'data/cuts.json'))
OUT=W+'data/final_cuts.json'; F=json.load(open(OUT)) if os.path.exists(OUT) else {}
mode=sys.argv[1]; only=sys.argv[2:]
def orig(slug,i):
    fn=f'{W}orig/{slug}/{i:03d}.jpg'
    if not os.path.exists(fn):
        os.makedirs(os.path.dirname(fn),exist_ok=True); open(fn,'wb').write(inat_photo(C[slug]['cands'][i]['url_original']))
    return Image.open(fn).convert('RGB')
def finish(rgba,slug,pose):
    arr=np.array(rgba); a=arr[:,:,3]>100
    lab,n=ndimage.label(a)
    if n==0: return None
    sizes=ndimage.sum(a,lab,range(1,n+1)); keep=ndimage.binary_dilation(lab==int(np.argmax(sizes))+1,iterations=2)
    arr[:,:,3]=np.where(keep,arr[:,:,3],0); ys,xs=np.where(arr[:,:,3]>8)
    c=Image.fromarray(arr).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); full=c.size
    c.thumbnail((640,640),Image.LANCZOS); c.save(f'{W}final/{slug}-cutout-{pose}.png')
    return {'w':c.width,'h':c.height,'full_w':full[0],'full_h':full[1]}
jobs=[(slug,p) for slug,ps in FINAL.items() if (not only or slug in only) for p in ps]
def prep(slug,p):
    i=p[0]; crop=p[3] if len(p)>3 else None
    a=A[f'{slug}/{i}']; im=orig(slug,i); s=im.width/a['src_w']
    box=crop or a['box']; m=max(12,int(0.08*max(box[2]-box[0],box[3]-box[1])))
    bx=(max(0,box[0]-m),max(0,box[1]-m),min(a['src_w'],box[2]+m),min(a['src_h'],box[3]+m))
    ob=tuple(int(round(v*s)) for v in bx); ob=(ob[0],ob[1],min(im.width,ob[2]),min(im.height,ob[3]))
    return i,a,im,s,bx,ob,crop
if mode=='mask':
    for slug,p in jobs:
        pose=p[1]; i,a,im,s,bx,ob,crop=prep(slug,p)
        if crop: print(slug,pose,'needs recut (custom crop)'); continue
        cut=Image.open(f'{W}cut/{slug}/{i:03d}.png'); al=Image.new('L',(a['src_w'],a['src_h']),0); al.paste(cut.split()[3],(a['box'][0],a['box'][1]))
        al=al.crop(bx).resize((ob[2]-ob[0],ob[3]-ob[1]),Image.LANCZOS); rgb=im.crop(ob); rgb.putalpha(al)
        r=finish(rgb,slug,pose)
        F[f'{slug}/{pose}']={'idx':i,'pose':pose,'faces':p[2],'mode':'mask',**(r or {'fail':True})}; print(slug,pose,r,flush=True)
    json.dump(F,open(OUT,'w'),indent=1)
else:
    todo=[(slug,p) for slug,p in jobs]
    prepped=[(slug,p,prep(slug,p)) for slug,p in todo]   # downloads happen outside the CPU lock
    for s0 in range(0,len(prepped),60):
        with heavy_cpu():
            from rembg import new_session,remove
            sess=new_session('isnet-general-use')
            for slug,p,(i,a,im,s,bx,ob,crop) in prepped[s0:s0+60]:
                pose=p[1]; c=im.crop(ob)
                if max(c.size)>1400: c.thumbnail((1400,1400),Image.LANCZOS)
                try: r=finish(remove(c,session=sess),slug,pose)
                except Exception as e: r=None; print('ERR',slug,pose,repr(e)[:80])
                F[f'{slug}/{pose}']={'idx':i,'pose':pose,'faces':p[2],'mode':'recut','crop':crop,**(r or {'fail':True})}; print(slug,pose,r,flush=True)
            del sess; gc.collect()
        json.dump(F,open(OUT,'w'),indent=1)
print('DONE')
