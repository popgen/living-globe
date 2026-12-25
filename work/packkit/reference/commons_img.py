import json,urllib.request,urllib.parse,time,os,io
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
UA={'User-Agent':'LivingGlobeAssetPack/0.1 (https://github.com/popgen/living-globe) python-urllib'}
OUT='/home/claude/mp-pack/pack/'
d=json.load(open('commons.json'))
for t,r in d.items():
    if r.get('w') and os.path.exists(OUT+r['file']): continue
    o=r['url_original']; pre='https://upload.wikimedia.org/wikipedia/commons/'
    if not o.startswith(pre): print('SKIP',t); continue
    path=o[len(pre):]; name=path.split('/')[-1]
    ok=False
    for w in ([1920,1280,960] if (r.get('original_w') or 9999)>1920 else [1280,960] if (r.get('original_w') or 0)>1280 else [960]):
        u=f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{path}/{w}px-{name}'
        try:
            raw=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
            im=Image.open(io.BytesIO(raw)).convert('RGB'); im.thumbnail((1600,1600)); os.makedirs(os.path.dirname(OUT+r['file']),exist_ok=True)
            im.save(OUT+r['file'],quality=80,optimize=True); r['w'],r['h']=im.size; r['url_downloaded']=u; ok=True; break
        except Exception as e: err=repr(e)[:80]; time.sleep(12)
    print('ok' if ok else 'FAIL '+err, r['file'],flush=True); time.sleep(8)
    json.dump(d,open('commons.json','w'),indent=1,ensure_ascii=False)
print('DONE')
