"""Reference photos into the pack: up to 4 per species, longest side 800 px, JPEG quality 78."""
import sys,json,os
sys.path.insert(0,'/home/claude/packs/half-moon-island/work/scripts')
from picks import REF
from PIL import Image
W='/home/claude/packs/half-moon-island/'; S=json.load(open(W+'species.json'))+json.load(open(W+'work/data/species_extra.json')); C=json.load(open(W+'work/data/cands.json'))
out={}
for sp in S:
    slug=sp['slug']; d=f"{W}pack/{sp['folder']}/{slug}"; os.makedirs(d,exist_ok=True); rows=[]
    for n,i in enumerate(REF.get(slug,[]),1):
        im=Image.open(f'{W}work/large/{slug}/{i:03d}.jpg').convert('RGB'); im.thumbnail((800,800),Image.LANCZOS)
        fn=f'{slug}-{n}.jpg'; im.save(f'{d}/{fn}',quality=78,optimize=True,progressive=True)
        rows.append({'file':f"{sp['folder']}/{slug}/{fn}",'idx':i,'w':im.width,'h':im.height})
    out[slug]=rows
json.dump(out,open(W+'work/data/refs.json','w'),indent=1)
n=sum(len(v) for v in out.values()); tot=sum(os.path.getsize(W+'pack/'+r['file']) for v in out.values() for r in v)
print(n,'reference photos',round(tot/1e6,2),'MB; species without photos:',[s for s,v in out.items() if not v])
