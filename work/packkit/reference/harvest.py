import json,urllib.request,urllib.parse,time,os,math,sys
from species_list import S
UA={'User-Agent':'living-globe-research/0.1 (asset pack; contact via github.com/popgen/living-globe)'}
def get(u):
    for k in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except Exception as e:
            time.sleep(3+4*k)
    raise RuntimeError('fail '+u)
def fetch(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
LA,LO=-13.1631,-72.5450
def km(la,lo): return math.hypot((lo-LO)*111.32*math.cos(math.radians(LA)),(la-LA)*110.57)
OUT='/home/claude/mp-pack/pack'; LIC='cc0,cc-by,cc-by-sa'
done={}
if os.path.exists('harvest.json'): done=json.load(open('harvest.json'))
for folder,slug,common,sci,tid in S:
    if slug in done: continue
    if tid is None:
        j=get('https://api.inaturalist.org/v1/taxa?q='+urllib.parse.quote(sci)+'&per_page=5'); time.sleep(1.1)
        m=[t for t in j['results'] if t['name']==sci]
        if not m: print(slug,'NO TAXON'); done[slug]={'taxon_id':None,'photos':[]}; continue
        tid=m[0]['id']
    picked=[]; seen_users=set(); local_total=None
    scopes=[('near',f'lat={LA}&lng={LO}&radius=12'),('peru','place_id=7513'),('world','')]
    for scope,q in scopes:
        if len(picked)>=3: break
        j=get(f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&{q}&quality_grade=research&photos=true&photo_license={LIC}&order_by=votes&per_page=30&locale=en'); time.sleep(1.1)
        if scope=='near': local_total=j['total_results']
        for o in j['results']:
            if len(picked)>=3: break
            if o['user']['login'] in seen_users: continue
            g=(o.get('geojson') or {}).get('coordinates')
            for p in o['photos'][:1]:
                if p.get('license_code') not in ('cc0','cc-by','cc-by-sa') or 'open-data' not in p['url']: continue
                seen_users.add(o['user']['login'])
                picked.append({'scope':scope,'obs':o['uri'],'obs_id':o['id'],'observed_on':o.get('observed_on'),'place':o.get('place_guess'),
                    'lat':g[1] if g and not o.get('obscured') else None,'lng':g[0] if g and not o.get('obscured') else None,
                    'km_from_citadel':round(km(g[1],g[0]),1) if g and not o.get('obscured') else None,
                    'observer':o['user']['login'],'license':p['license_code'],'attribution':p['attribution'],'photo_id':p['id'],'url_square':p['url'],
                    'w':(p.get('original_dimensions') or {}).get('width'),'h':(p.get('original_dimensions') or {}).get('height')})
    d=f'{OUT}/{folder}/{slug}'; os.makedirs(d,exist_ok=True)
    for i,p in enumerate(picked):
        size='large' if i==0 else 'medium'
        u=p['url_square'].replace('/square.',f'/{size}.')
        ext=u.rsplit('.',1)[-1].split('?')[0].lower(); ext='jpg' if ext in('jpeg','jpg') else ext
        fn=f'{slug}-{i+1}.{ext}'
        try:
            open(f'{d}/{fn}','wb').write(fetch(u)); p['file']=f'{folder}/{slug}/{fn}'; p['size']=size
            p['url_original']=p['url_square'].replace('/square.','/original.'); p['url_downloaded']=u
        except Exception as e: p['file']=None
    done[slug]={'taxon_id':tid,'folder':folder,'common':common,'sci':sci,'local_open_licence_obs':local_total,'photos':[p for p in picked if p.get('file')]}
    print(slug,tid,'local',local_total,[ (p['scope'],p['license']) for p in done[slug]['photos']],flush=True)
    json.dump(done,open('harvest.json','w'),indent=1)
print('DONE')
