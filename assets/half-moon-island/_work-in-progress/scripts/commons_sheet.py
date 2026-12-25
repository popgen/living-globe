import sys,json,os
from PIL import Image,ImageDraw,ImageFont
Image.MAX_IMAGE_PIXELS=None
W='/home/claude/packs/half-moon-island/work/'; d=json.load(open(W+'data/commons_dl.json'))
a,b=int(sys.argv[1]),int(sys.argv[2]); cell=300; cols=5
items=[(int(v['raw'].split('/')[-1][:3]),t,v) for t,v in d.items() if v.get('ok')]; items=[x for x in sorted(items) if a<=x[0]<b]
rows=(len(items)+cols-1)//cols; font=ImageFont.load_default(size=14)
sh=Image.new('RGB',(cols*cell,rows*(cell-60)),(40,40,40)); dr=ImageDraw.Draw(sh)
for k,(n,t,v) in enumerate(items):
    im=Image.open(W+v['raw']).convert('RGB'); im.thumbnail((cell-4,cell-64)); x,y=(k%cols)*cell,(k//cols)*(cell-60)
    sh.paste(im,(x+(cell-im.width)//2,y+(cell-60-im.height)//2)); dr.rectangle((x,y,x+cell-1,y+16),fill=(0,0,0)); dr.text((x+2,y),f'{n} {t[:36]}',fill=(255,255,0),font=font)
out=f'{W}sheets/commons-{a:03d}.jpg'; sh.save(out,quality=82); print(out,sh.size,len(items))
