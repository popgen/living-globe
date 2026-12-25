"""Download candidate Commons photos as standard-size thumbnails (thumb.wikimedia.org) through the shared rate limiter."""
import sys,json,os,io
sys.path.insert(0,'/home/claude/packkit'); sys.path.insert(0,'/home/claude/packs/half-moon-island/work/scripts')
from ratelimit import wm_get
from commons_pick import P,raw
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
W='/home/claude/packs/half-moon-island/work/'; OUT=W+'data/commons_dl.json'
d=json.load(open(OUT)) if os.path.exists(OUT) else {}
os.makedirs(W+'commons/raw',exist_ok=True)
KEEP=set(range(0,34))|{70,72,34,35,36,40,41,42,43,44,48,49,50,53,54,57,58,59,64,65,69,74,75,76,78,79,80,81,88,89,90,92,94,96,101,102,104,105,107,109,112,114,116,117,120,123,124}
for n,t in enumerate(P):
    if n not in KEEP: continue
    if t in d and (d[t].get('ok') or d[t].get('fails',0)>=2): continue
    r=raw[t]; name=r['rawpath'].split('/')[-1]
    widths=[1920,1280,960] if r['w']>=1920 else [1280,960] if r['w']>=1280 else [960] if r['w']>=960 else [500]
    rec=d.get(t,{'title':t,'orig_w':r['w'],'orig_h':r['h'],'rawpath':r['rawpath'],'fails':0}); ok=False
    for w in widths[:2]:
        u=f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{r['rawpath']}/{w}px-{name}"
        try:
            b=wm_get(u,tries=2); im=Image.open(io.BytesIO(b)); im.load()
            fn=f'commons/raw/{n:03d}.jpg'; open(W+fn,'wb').write(b)
            rec.update({'ok':True,'raw':fn,'url_downloaded':u,'dl_w':im.size[0],'dl_h':im.size[1]}); ok=True; break
        except Exception as e: rec['err']=repr(e)[:100]
    if not ok: rec['fails']=rec.get('fails',0)+1
    d[t]=rec; print(n,'ok' if ok else 'FAIL '+rec.get('err',''),t,flush=True)
    json.dump(d,open(OUT,'w'),indent=1,ensure_ascii=False)
print('DONE')
