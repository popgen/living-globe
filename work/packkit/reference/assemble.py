import json,os,re,csv,shutil,glob,datetime
from PIL import Image
PACK='/home/claude/mp-pack/pack/'; R='/home/claude/mp-pack/research/'
from species_list import S
more=json.load(open('more.json')); CUT_PICK=json.load(open('cut_pick.json')); harv=json.load(open('harvest.json')); com=json.load(open('commons.json')); cuts=json.load(open('cutouts.json'))
LIC={'cc0':('CC0 1.0','https://creativecommons.org/publicdomain/zero/1.0/'),'cc-by':('CC BY 4.0','https://creativecommons.org/licenses/by/4.0/'),'cc-by-sa':('CC BY-SA 4.0','https://creativecommons.org/licenses/by-sa/4.0/')}
GOOD_CUT=['torrent-duck','green-and-white-hummingbird','white-bellied-hummingbird','chestnut-breasted-coronet','long-tailed-sylph','andean-motmot','andean-guan','rufous-collared-sparrow','blue-and-white-swallow','fasciated-tiger-heron','torrent-tyrannulet','dusky-green-oropendola','american-kestrel','mountain-viscacha','llama','bolivian-squirrel','spiny-whorltail-iguana','ochoa-whorltail-iguana','oxyrhopus-erdisii','alala-sister','actinote-negra','telesiphe-longwing','chorinea-sylphina','madyes-swallowtail','blue-doctor','oileus-owl-butterfly','sunburst-satyr','monarch','silver-garden-orbweaver']
PHOTO_NOTES={'wildlife/mammals/andean-white-eared-opossum/andean-white-eared-opossum-1.jpg':'May show a dead animal. Check before use.',
 'wildlife/mammals/neotropical-river-otter/neotropical-river-otter-2.jpg':'Shows tracks in mud, not the animal.',
 'wildlife/mammals/white-tailed-deer/white-tailed-deer-1.jpg':'Distant record shot.',
 'wildlife/birds/andean-condor/andean-condor-1.jpg':'Distant bird; none of the condor photos were taken at Machu Picchu.'}
# ---- research, keyed by taxon id / scientific name
research={}; overviews=[]
for f in ['birds','mammals_reptiles','invertebrates','orchids','vegetation']:
    p=R+f+'.json'
    if not os.path.exists(p): continue
    for e in json.load(open(p)):
        e['_file']=f+'.json'
        if not e.get('scientific_name') or 'overview' in (e.get('slug') or ''): overviews.append(e); continue
        research[('slug',e['slug'])]=e; research[(e.get('inat_taxon_id'),)]=e; research[('sci',e['scientific_name'].split(' (')[0].strip().lower())]=e
ALIAS={'mountain-caracara':'mountain-caracara','alnus-acuminata-aliso':'andean-alder','tree-ferns-cyathea':'tree-ferns','chusquea-bamboo':'chusquea-bamboo','podocarpus-glomeratus-intimpa':'intimpa-podocarpus','weinmannia':'weinmannia','clusia':'clusia','usnea-old-mans-beard':'epiphytic-mosses-and-lichens','epidendrum-secundum':'winay-wayna-crucifix-orchid'}
def find_research(tid,sci,slug):
    if slug in ALIAS and ('slug',ALIAS[slug]) in research: return research[('slug',ALIAS[slug])]
    for k in [(tid,),('sci',sci.lower())]:
        if k in research: return research[k]
    g=sci.lower().split()[0]
    for k,e in research.items():
        if k[0]=='sci' and (k[1].split()[0]==g and (len(sci.split())==1 or k[1].split()[-1]==sci.lower().split()[-1])): return e
    for k,e in research.items():
        if k[0]=='sci' and g in k[1] and len(sci.split())==1: return e
    return None
assets=[]; species_rows=[]
def recompress(path,maxpx,q):
    im=Image.open(path)
    if max(im.size)>maxpx or os.path.getsize(path)>150000:
        im=im.convert('RGB'); im.thumbnail((maxpx,maxpx)); im.save(path,quality=q,optimize=True)
    return Image.open(path).size
for folder,slug,common,sci,_ in S:
    v=harv.get(slug,{'photos':[],'taxon_id':None}); tid=v.get('taxon_id'); cat=folder.split('/')[0]
    d=PACK+f'{folder}/{slug}'; os.makedirs(d,exist_ok=True)
    e=find_research(tid,sci,slug)
    files=[]
    for p in v['photos']:
        w,h=recompress(PACK+p['file'],1024,78)
        ln,lu=LIC[p['license']]
        near=p['scope']=='near'
        where=(f"{p['place']}" if p.get('place') else 'location not given')
        desc=f"{common} ({sci}). Photographed {('on '+p['observed_on']+' ') if p.get('observed_on') else ''}at {where}" + (f", about {p['km_from_citadel']} km from the citadel." if p.get('km_from_citadel') is not None and near else '.') + ('' if near else ' Not taken at Machu Picchu: no openly licensed local photo was available, so this one is from elsewhere in ' + ('Peru.' if p['scope']=='peru' else 'the species range.'))
        a={'file':p['file'],'category':cat,'group':folder.split('/')[1],'kind':'photo','subject':common,'species':{'common_name':common,'scientific_name':sci,'inat_taxon_id':tid},
           'location':None,'taken_near_machu_picchu':near,'taken_at':{'place':p.get('place'),'lat':p.get('lat'),'lng':p.get('lng'),'km_from_citadel':p.get('km_from_citadel'),'date':p.get('observed_on')},
           'description':desc,'source':'iNaturalist','source_url':p['obs'],'original_url':p['url_original'],'license':ln,'license_url':lu,'attribution':p['attribution'],'author':p['observer'],
           'width':w,'height':h,'modifications':'Recompressed from the iNaturalist '+p['size']+' size.'}
        if p['file'] in PHOTO_NOTES: a['note']=PHOTO_NOTES[p['file']]
        assets.append(a); files.append(a)
    cut=None
    if slug in CUT_PICK and cuts.get(slug):
        c=[r for r in cuts[slug] if r['photo_index']==CUT_PICK[slug]][0]; src=[a for a in files if a['file']==c['src']][0]
        im=Image.open(c['png']); im.thumbnail((640,640)); fn=f'{folder}/{slug}/{slug}-cutout.webp'; im.save(PACK+fn,quality=88,method=6)
        cut={'file':fn,'category':cat,'group':folder.split('/')[1],'kind':'cutout','subject':common,'species':src['species'],'location':None,'taken_near_machu_picchu':src['taken_near_machu_picchu'],'taken_at':src['taken_at'],
             'description':f"{common} with the background removed (transparent), for placing in a scene. Automatic cutout, checked by eye at small size only: inspect edges before use.",
             'source':'iNaturalist','source_url':src['source_url'],'original_url':src['original_url'],'license':src['license'],'license_url':src['license_url'],'attribution':src['attribution'],'author':src['author'],
             'width':im.width,'height':im.height,'derived_from':src['file'],'modifications':'Background removed, cropped to the subject, resized.'}
        assets.append(cut)
    info={'slug':slug,'common_name':common,'scientific_name':sci,'inat_taxon_id':tid,'inat_url':f'https://www.inaturalist.org/taxa/{tid}' if tid else None,'folder':f'{folder}/{slug}',
          'photos':[a['file'].split('/')[-1] for a in files],'cutout':cut['file'].split('/')[-1] if cut else None,
          'openly_licensed_local_observations':v.get('local_open_licence_obs'),'more_openly_licensed_photos':more.get(slug,[]),'research':{k:val for k,val in (e or {}).items() if not k.startswith('_')} if e else None,'research_file':('references/research/'+e['_file']) if e else None}
    json.dump(info,open(d+'/info.json','w'),indent=1,ensure_ascii=False)
    species_rows.append((folder,slug,common,sci,tid,len(files),bool(cut),e))
# ---- Commons
def clean_author(s):
    s=s or ''
    while True:
        t=re.sub(r'\.mw-parser-output[^{}]*\{[^{}]*\}','',s)
        if t==s: break
        s=t
    s=re.sub(r'\s+',' ',s).strip()
    return s[:160] or 'unknown'
for t,r in com.items():
    if not r.get('w') or not os.path.exists(PACK+r['file']): continue
    cat=r['folder'].split('/')[0]; au=clean_author(r.get('author')); lic=(r.get('license') or '').strip()
    desc=(r.get('commons_description') or '').strip(); desc=re.sub(r'^(English|Español|Deutsch|Français|Čeština|Nederlands|Português)\s*:\s*','',desc)
    a={'file':r['file'],'category':cat,'group':r['folder'].split('/')[1] if cat!='wildlife' else 'mammals','kind':'photo','subject':r['topic'],'species':({'common_name':'Llama','scientific_name':'Lama glama','inat_taxon_id':121026} if cat=='wildlife' else None),
       'location':r['location'],'description':(r['topic']+'. '+(desc[:260] if desc else re.sub(r'\.(jpe?g|JPG)$','',t))).strip(),'commons_title':t,
       'source':'Wikimedia Commons','source_url':r['source_page'],'original_url':r['url_original'],'license':lic,'license_url':r.get('license_url'),
       'attribution':(r.get('attribution_requested') or au)+' / Wikimedia Commons / '+lic,'author':au,'date':r.get('date'),'width':r['w'],'height':r['h'],'license_note':r.get('license_note'),'modifications':f"Resized from the original ({r.get('original_w')} x {r.get('original_h')} px)."}
    assets.append(a)
json.dump({'assets':assets,'species_rows':[(a,b,c,d,e,f,g,bool(h)) for a,b,c,d,e,f,g,h in species_rows]},open('assembled.json','w'),indent=1,ensure_ascii=False)
tot=sum(os.path.getsize(PACK+a['file']) for a in assets)
print(len(assets),'assets',round(tot/1e6,1),'MB; species',len(species_rows),'with research',sum(1 for r in species_rows if r[7]),'no photos:',[r[1] for r in species_rows if r[5]==0])
print('no research:',[r[1] for r in species_rows if not r[7]])
