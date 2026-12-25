import json,urllib.request,time,re,os,sys
sys.path.insert(0,'/home/claude/packkit')
from ratelimit import inat_get
SITES={
 'boulders-beach':{'name':'Boulders Beach penguin colony','region':'Simon\'s Town, Table Mountain National Park, South Africa','continent':'Africa','lat':-34.1972,'lng':18.4513,'near_km':3,'region_km':150},
 'sungei-buloh':{'name':'Sungei Buloh Wetland Reserve','region':'Singapore','continent':'Asia','lat':1.4470,'lng':103.7300,'near_km':3,'region_km':40},
 'plitvice-lakes':{'name':'Plitvice Lakes National Park','region':'Croatia','continent':'Europe','lat':44.8800,'lng':15.6160,'near_km':8,'region_km':200},
 'anhinga-trail':{'name':'Anhinga Trail','region':'Everglades National Park, Florida, USA','continent':'North America','lat':25.3823,'lng':-80.6094,'near_km':4,'region_km':120},
 'zealandia':{'name':'Zealandia Te Māra a Tāne ecosanctuary','region':'Wellington, New Zealand','continent':'Oceania','lat':-41.2900,'lng':174.7530,'near_km':3,'region_km':150},
 'half-moon-island':{'name':'Half Moon Island','region':'South Shetland Islands, Antarctica','continent':'Antarctica','lat':-62.5940,'lng':-59.9000,'near_km':6,'region_km':400},
}
GROUPS=[('birds','wildlife/birds','iconic_taxa=Aves',22),('mammals','wildlife/mammals','iconic_taxa=Mammalia',8),('reptiles-amphibians','wildlife/reptiles-amphibians','iconic_taxa=Reptilia,Amphibia',8),
 ('fish','wildlife/fish','iconic_taxa=Actinopterygii',6),('invertebrates','wildlife/invertebrates','iconic_taxa=Insecta,Arachnida',12),('marine-and-other','wildlife/marine-and-other','iconic_taxa=Mollusca,Animalia',8),
 ('plants','vegetation/plants','iconic_taxa=Plantae',22),('fungi-and-lichens','vegetation/fungi-and-lichens','iconic_taxa=Fungi,Chromista',6)]
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower().replace("'",'')).strip('-')
for site,c in SITES.items():
    d=f'/home/claude/packs/{site}'; os.makedirs(d+'/work',exist_ok=True); os.makedirs(d+'/research',exist_ok=True); os.makedirs(d+'/pack',exist_ok=True)
    c=dict(c,slug=site); species=[]; totals={}
    for g,folder,q,n in GROUPS:
        j=inat_get(f"https://api.inaturalist.org/v1/observations/species_counts?lat={c['lat']}&lng={c['lng']}&radius={c['near_km']}&quality_grade=research&{q}&per_page={n}&locale=en")
        totals[g]=j['total_results']; used=set()
        for r in j['results']:
            t=r['taxon']; common=t.get('preferred_common_name') or t['name']; s=slug(common)
            if s in used or r['count']<2 and len(j['results'])>6: continue
            used.add(s); species.append({'group':g,'folder':folder,'slug':s,'common':common,'sci':t['name'],'taxon_id':t['id'],'local_records':r['count']})
    c['species_totals_recorded']=totals
    json.dump(c,open(d+'/config.json','w'),indent=1,ensure_ascii=False); json.dump(species,open(d+'/species.json','w'),indent=1,ensure_ascii=False)
    print(site,totals,len(species),flush=True)
