"""Download small (240 px) previews of the leading candidates per species, and build numbered contact sheets for choosing by eye."""
import sys,json,os,io,concurrent.futures as cf
sys.path.insert(0,'/home/claude/packkit')
from ratelimit import inat_photo
from PIL import Image,ImageDraw,ImageFont
W='/home/claude/packs/half-moon-island/'; S=json.load(open(W+'species.json'))+json.load(open(W+'work/data/species_extra.json')); C=json.load(open(W+'work/data/cands.json'))
N={'chinstrap-penguin':160,'gentoo-penguin':70,'antarctic-fur-seal':60,'weddell-seal':50,'southern-elephant-seal':50,'brown-skua':50,'kelp-gull':50,'antarctic-tern':50,'snowy-sheathbill':50,'imperial-shag':50,'wilsons-storm-petrel':50,'humpback-whale':50,'macaroni-penguin':50,'adelie-penguin':40}
only=sys.argv[1:]
def order(cs):
    # near first, then region, then world; first photo of each observation before second and third photos
    rank={'near':0,'region':1,'world':2}
    return sorted(range(len(cs)),key=lambda i:(rank[cs[i]['scope']], cs[i]['photo_index_in_obs']>0, i))
def get(a):
    slug,i,c=a; fn=f'{W}work/thumbs/{slug}/{i:03d}.jpg'
    if os.path.exists(fn): return
    try: open(fn,'wb').write(inat_photo(c['url_square'].replace('/square.','/small.')))
    except Exception as e: print('ERR',slug,i,repr(e)[:80],flush=True)
font=ImageFont.load_default(size=15)
for sp in S:
    slug=sp['slug']
    if only and slug not in only: continue
    if slug not in C: continue
    cs=C[slug]['cands']; animal=sp['folder'].startswith('wildlife'); n=N.get(slug,40 if animal else 20)
    idx=order(cs)[:n]; os.makedirs(f'{W}work/thumbs/{slug}',exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(get,[(slug,i,cs[i]) for i in idx]))
    cell=150; cols=10; per=50
    for s in range(0,len(idx),per):
        part=idx[s:s+per]; rows=(len(part)+cols-1)//cols
        sheet=Image.new('RGB',(cols*cell,rows*cell+22),(40,40,40)); d=ImageDraw.Draw(sheet)
        d.text((4,2),f"{slug}  ({sp['common']})  sheet {s//per+1}   N=near site  R=region  W=elsewhere",fill=(255,255,255),font=font)
        for k,i in enumerate(part):
            fn=f'{W}work/thumbs/{slug}/{i:03d}.jpg'
            x,y=(k%cols)*cell,(k//cols)*cell+22
            try:
                im=Image.open(fn).convert('RGB'); im.thumbnail((cell-2,cell-2)); sheet.paste(im,(x+(cell-im.width)//2,y+(cell-im.height)//2))
            except Exception: pass
            sc=cs[i]['scope'][0].upper(); col={'N':(80,255,80),'R':(255,220,60),'W':(255,110,110)}[sc]
            d.rectangle((x,y,x+46,y+17),fill=(0,0,0)); d.text((x+2,y),f'{i}{sc}',fill=col,font=font)
        sheet.save(f'{W}work/sheets/pre-{slug}-{s//per+1}.jpg',quality=80)
    print(slug,len(idx),flush=True)
print('DONE')
