"""Large previews of the final cutouts, for the last check by eye: each on grey and on blue."""
import sys,json,os
from PIL import Image,ImageDraw,ImageFont
W='/home/claude/packs/half-moon-island/work/'; F=json.load(open(W+'data/final_cuts.json'))
keys=[k for k in F if not F[k].get('fail') and (not sys.argv[2:] or k.split('/')[0] in sys.argv[2:])]
tag=sys.argv[1]; font=ImageFont.load_default(size=15); cell=370; cols=4; per=8
for s in range(0,len(keys),per):
    part=keys[s:s+per]; rows=(len(part)+cols-1)//cols; sh=Image.new('RGB',(cols*cell,rows*cell),(30,30,30)); d=ImageDraw.Draw(sh)
    for k,key in enumerate(part):
        slug,pose=key.split('/'); x,y=(k%cols)*cell,(k//cols)*cell
        b=Image.new('RGB',(cell-4,cell-4),(125,125,125)); ImageDraw.Draw(b).rectangle((0,(cell-4)//2,cell,cell),fill=(55,85,125))
        im=Image.open(f'{W}final/{slug}-cutout-{pose}.png'); im.thumbnail((cell-14,cell-34)); b.paste(im,((cell-4-im.width)//2,22+(cell-28-im.height)//2),im); sh.paste(b,(x+2,y+2))
        d.rectangle((x+2,y+2,x+cell-3,y+19),fill=(0,0,0)); f=F[key]; d.text((x+4,y+2),f"{slug[:22]} {pose} {f['w']}x{f['h']} {f['faces']} {f['mode'][0]}",fill=(255,255,0),font=font)
    out=f'{W}sheets/final-{tag}-{s//per+1}.jpg'; sh.save(out,quality=85); print(out)
