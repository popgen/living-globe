"""Reference photos from Wikimedia Commons for species that have no openly licensed photo on iNaturalist.
Reads the species category pages already saved in work/commons/, fetches each chosen file page and a standard-size thumbnail through the shared limiter."""
import sys,json,os,re,html,io,urllib.parse
sys.path.insert(0,'/home/claude/packkit')
from ratelimit import wm_get
from PIL import Image
W='/home/claude/packs/half-moon-island/work/'; OUT=W+'data/wm_species_photos.json'
R=json.load(open(OUT)) if os.path.exists(OUT) else {}
JOBS=[('mastodia-tessellata','Category_Mastodia_tessellata.html','Mastodia y Papúa.jpg'),('curnon-granulosa','Category_Curnon_granulosa.html','Curnon granulosa, specimen from King George Island - Heterobranch Sea Slugs (10.3390-d17050330) Figure 7 (cropped).png')]
def strip(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<style.*?</style>','',s or '',flags=re.S)))).strip()
for slug,cat,title in JOBS:
    if slug in R and R[slug].get('ok'): continue
    h=open(W+'commons/'+cat).read().replace('&#95;','_'); rec={'slug':slug,'title':title}
    for m in re.finditer(r'<li class="gallerybox".*?</li>',h,re.S):
        b=m.group(0); t=re.search(r'class="galleryfilename[^"]*"[^>]*title="File:([^"]+)"',b)
        if t and html.unescape(t.group(1))==title:
            s=re.search(r'src="https://(?:upload|thumb)\.wikimedia\.org/wikipedia/commons/thumb/([0-9a-f]/[0-9a-f]{2}/[^/"]+)/',b)
            rec['rawpath']=s.group(1); rec['orig_w']=int(re.search(r'data-file-width="(\d+)"',b).group(1)); rec['orig_h']=int(re.search(r'data-file-height="(\d+)"',b).group(1))
    try:
        page='https://commons.wikimedia.org/wiki/File:'+urllib.parse.quote(title.replace(' ','_'))
        p=wm_get(page,tries=3).decode('utf-8','replace').replace('&#95;','_')
        m=re.search(r'<div class="fullMedia">.*?href="([^"]+)"',p,re.S); orig=html.unescape(m.group(1)) if m else None
        if orig and orig.startswith('//'): orig='https:'+orig
        aut=re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>',p,re.S); dat=re.search(r'id="fileinfotpl_date".*?</td>\s*<td[^>]*>(.*?)</td>',p,re.S); des=re.search(r'id="fileinfotpl_desc".*?</td>\s*<td[^>]*>(.*?)</td>',p,re.S)
        src=re.search(r'id="fileinfotpl_src".*?</td>\s*<td[^>]*>(.*?)</td>',p,re.S); geo=re.search(r'data-lat="([-\d.]+)"[^>]*data-lon="([-\d.]+)"',p)
        rec.update({'source_page':page,'url_original':orig.split('?')[0] if orig else None,'licenses':[strip(x) for x in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>',p,re.S)],
            'license_links':[strip(x) for x in re.findall(r'class="licensetpl_link"[^>]*>(.*?)</span>',p,re.S)],'author':strip(aut.group(1)) if aut else None,'date':strip(dat.group(1))[:80] if dat else None,
            'commons_description':strip(des.group(1))[:600] if des else None,'source_text':strip(src.group(1))[:300] if src else None,'geo':geo.groups() if geo else None})
        name=rec['rawpath'].split('/')[-1]; ext='.png' if name.lower().endswith('.png') else ''
        for w in ([960] if rec['orig_w']>=960 else [500]):
            u=f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{rec['rawpath']}/{w}px-{name}"
            b=wm_get(u,tries=3); im=Image.open(io.BytesIO(b)); im.load(); fn=f'commons/raw/sp-{slug}.{"png" if ext else "jpg"}'; open(W+fn,'wb').write(b)
            rec.update({'ok':True,'raw':fn,'url_downloaded':u,'dl_w':im.size[0],'dl_h':im.size[1]})
    except Exception as e: rec['err']=repr(e)[:120]
    R[slug]=rec; json.dump(R,open(OUT,'w'),indent=1,ensure_ascii=False); print(slug,rec.get('ok'),rec.get('licenses'),rec.get('author'),rec.get('err'),flush=True)
print('DONE')
