"""Contact sheets of cutout candidates on a two-tone background, so that halos and missing parts show."""
import sys,json,os
sys.path.insert(0,'/home/claude/packs/half-moon-island/work/scripts')
from picks import CUT
from PIL import Image,ImageDraw,ImageFont
W='/home/claude/packs/half-moon-island/work/'; res=json.load(open(W+'data/cuts.json')); C=json.load(open(W+'data/cands.json'))
font=ImageFont.load_default(size=15); cell=250; cols=6
def bg(w,h):
    im=Image.new('RGB',(w,h),(120,120,120)); d=ImageDraw.Draw(im); d.rectangle((0,h//2,w,h),fill=(60,90,130)); return im
for slug in (sys.argv[1:] or list(CUT)):
    items=[i for i in CUT[slug] if os.path.exists(f'{W}cut/{slug}/{i:03d}.png')]
    if not items: print(slug,'none'); continue
    per=18
    for s in range(0,len(items),per):
        part=items[s:s+per]; rows=(len(part)+cols-1)//cols
        sh=Image.new('RGB',(cols*cell,rows*cell+22),(30,30,30)); d=ImageDraw.Draw(sh)
        d.text((4,2),f'{slug} cutout candidates {s//per+1}  (index, scope, cut size, edges touched)',fill=(255,255,255),font=font)
        for k,i in enumerate(part):
            x,y=(k%cols)*cell,(k//cols)*cell+22; r=res[f'{slug}/{i}']
            b=bg(cell-4,cell-4); im=Image.open(f'{W}cut/{slug}/{i:03d}.png'); im.thumbnail((cell-16,cell-36))
            b.paste(im,((cell-4-im.width)//2,24+(cell-28-im.height)//2),im); sh.paste(b,(x+2,y+2))
            d.rectangle((x+2,y+2,x+cell-3,y+19),fill=(0,0,0))
            d.text((x+4,y+2),f"{i}{C[slug]['cands'][i]['scope'][0].upper()} {r['w']}x{r['h']} t{r['touch']}",fill=(255,255,0),font=font)
        out=f'{W}sheets/cut-{slug}-{s//per+1}.jpg'; sh.save(out,quality=82); print(out,sh.size)
