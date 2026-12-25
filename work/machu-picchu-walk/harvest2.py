import json,urllib.request,time,os,math
from species_list import S
UA={'User-Agent':'living-globe-research/0.1 (asset pack; github.com/popgen/living-globe)'}
def get(u):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except Exception as e: time.sleep(3+4*k)
    raise RuntimeError('fail '+u)
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
LA,LO=-13.1631,-72.5450
def km(la,lo): return math.hypot((lo-LO)*111.32*math.cos(math.radians(LA)),(la-LA)*110.57)
OUT='/home/claude/mp-pack/pack/'; LIC='cc0,cc-by,cc-by-sa'; TARGET=8; REFS=40
h=json.load(open('harvest.json')); more=json.load(open('more.json')) if os.path.exists('more.json') else {}
for folder,slug,common,sci,_ in S:
    v=h.get(slug)
    if not v or not v.get('taxon_id') or slug in more: continue
    tid=v['taxon_id']; have={p['photo_id'] for p in v['photos']}; users={}
    for p in v['photos']: users[p['observer']]=users.get(p['observer'],0)+1
    plant=folder.startswith('vegetation'); cands=[]
    for scope,q in [('near',f'lat={LA}&lng={LO}&radius=12'),('peru','place_id=7513')]:
        if scope=='peru' and len(cands)+len(v['photos'])>=TARGET+REFS: break
        j=get(f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&{q}&quality_grade=research&photos=true&photo_license={LIC}&order_by=votes&per_page=80&locale=en'); time.sleep(1.1)
        for o in j['results']:
            g=(o.get('geojson') or {}).get('coordinates'); obsc=o.get('obscured')
            for p in o['photos'][: (3 if plant else 2)]:
                if p['id'] in have or p.get('license_code') not in ('cc0','cc-by','cc-by-sa') or 'open-data' not in p['url']: continue
                have.add(p['id'])
                cands.append({'scope':scope,'obs':o['uri'],'obs_id':o['id'],'observed_on':o.get('observed_on'),'place':o.get('place_guess'),'lat':g[1] if g and not obsc else None,'lng':g[0] if g and not obsc else None,
                  'km_from_citadel':round(km(g[1],g[0]),1) if g and not obsc else None,'observer':o['user']['login'],'license':p['license_code'],'attribution':p['attribution'],'photo_id':p['id'],'url_square':p['url'],
                  'url_original':p['url'].replace('/square.','/original.')})
    n=len(v['photos']); refs=[]
    for c in cands:
        if n<TARGET and users.get(c['observer'],0)<2:
            u=c['url_square'].replace('/square.','/medium.'); ext=u.rsplit('.',1)[-1].split('?')[0].lower(); ext='jpg' if ext in('jpeg','jpg') else ext
            fn=f'{slug}-{n+1}.{ext}'
            try:
                open(f'{OUT}{folder}/{slug}/{fn}','wb').write(fetch(u)); c['file']=f'{folder}/{slug}/{fn}'; c['size']='medium'; c['url_downloaded']=u
                v['photos'].append(c); users[c['observer']]=users.get(c['observer'],0)+1; n+=1; continue
            except Exception as e: pass
        if len(refs)<REFS: refs.append({k:c[k] for k in ('scope','obs','observed_on','place','km_from_citadel','observer','license','attribution','photo_id','url_original')})
    more[slug]=refs
    print(slug,'files',n,'refs',len(refs),flush=True)
    json.dump(h,open('harvest.json','w'),indent=1); json.dump(more,open('more.json','w'),indent=1)
print('DONE')
