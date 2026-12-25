import json,urllib.request,urllib.parse,time,os,re,io,html
from PIL import Image
from commons_list import C
Image.MAX_IMAGE_PIXELS=None
UA={'User-Agent':'LivingGlobeAssetPack/0.1 (https://github.com/popgen/living-globe) python-urllib'}
def fetch(u,tries=4):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
        except Exception as e:
            err=e; time.sleep(8+10*k)
    raise err
def strip(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s or ''))).strip()
OUT='/home/claude/mp-pack/pack'
done={}
if os.path.exists('commons.json'): done=json.load(open('commons.json'))
for folder,loc,topic,titles in C:
    os.makedirs(f'{OUT}/{folder}',exist_ok=True)
    base=folder.split('/')[-1]
    for n,t in enumerate(titles,1):
        if t in done: continue
        page='https://commons.wikimedia.org/wiki/File:'+urllib.parse.quote(t.replace(' ','_'))
        try:
            h=fetch(page).decode('utf-8','replace'); time.sleep(2.5)
            m=re.search(r'<div class="fullMedia">.*?href="([^"]+)"',h,re.S) or re.search(r'href="(https://upload\.wikimedia\.org/wikipedia/commons/[0-9a-f]/[0-9a-f]{2}/[^"]+)"',h)
            orig=html.unescape(m.group(1)); orig=('https:'+orig) if orig.startswith('//') else orig
            lic=re.search(r'class="licensetpl_short"[^>]*>(.*?)</span>',h,re.S); licl=re.search(r'class="licensetpl_link"[^>]*>(.*?)</span>',h,re.S)
            aut=re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S); dat=re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S)
            des=re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S); attr=re.search(r'class="licensetpl_attr"[^>]*>(.*?)</span>',h,re.S)
            raw=fetch(orig); time.sleep(2.5)
            im=Image.open(io.BytesIO(raw)); ow,oh=im.size; im=im.convert('RGB'); im.thumbnail((1920,1920))
            fn=f'{base}-{n:02d}.jpg'; im.save(f'{OUT}/{folder}/{fn}',quality=85,optimize=True)
            done[t]={'file':f'{folder}/{fn}','folder':folder,'location':loc,'topic':topic,'title':t,'source_page':page,'url_original':orig,'original_w':ow,'original_h':oh,'w':im.width,'h':im.height,
                'license':strip(lic.group(1)) if lic else None,'license_url':strip(licl.group(1)) if licl else None,'author':strip(aut.group(1)) if aut else None,'attribution_requested':strip(attr.group(1)) if attr else None,
                'date':strip(dat.group(1))[:60] if dat else None,'commons_description':strip(des.group(1))[:400] if des else None}
            print('ok',fn,done[t]['license'],'|',(done[t]['author'] or '')[:40],flush=True)
        except Exception as e:
            print('FAIL',t,repr(e)[:120],flush=True)
        json.dump(done,open('commons.json','w'),indent=1,ensure_ascii=False)
print('DONE')
