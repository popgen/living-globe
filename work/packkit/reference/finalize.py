import json,os,csv,shutil,re,datetime,collections
PACK='/home/claude/mp-pack/pack/'; R='/home/claude/mp-pack/research/'
A=json.load(open('assembled.json')); assets=A['assets']
os.makedirs(PACK+'references/research',exist_ok=True)
for f in ['birds','mammals_reptiles','invertebrates','orchids','vegetation','locations','atmosphere']:
    shutil.copy(R+f+'.json',PACK+'references/research/'+f+'.json')
shutil.copy(R+'BRIEF.md',PACK+'references/research/RESEARCH-BRIEF.md')
res={f:json.load(open(R+f+'.json')) for f in ['birds','mammals_reptiles','invertebrates','orchids','vegetation','locations','atmosphere']}
LOCS=[e for e in res['locations']]
locname={e['slug']:e['name'] for e in LOCS}
def md(s): return (str(s) if s is not None else '').replace('|','/').replace('\n',' ').strip()
# ---------- manifest
today='2026-12-24'
by_cat=collections.Counter(a['category'] for a in assets); by_kind=collections.Counter(a['kind'] for a in assets); by_lic=collections.Counter(a['license'] for a in assets)
species=collections.OrderedDict()
for a in assets:
    if a.get('species') and a['source']=='iNaturalist': species.setdefault(a['species']['scientific_name'],a['species'])
manifest={'pack':'machu-picchu','title':'Machu Picchu research and asset pack for Living globe','generated':today,
 'root':'assets/machu-picchu','licence_policy':'Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial (NC) and no-derivatives (ND) licences were excluded. Every asset keeps its own licence and attribution below; CC BY-SA assets and anything derived from them must stay under CC BY-SA.',
 'counts':{'assets':len(assets),'by_category':dict(by_cat),'by_kind':dict(by_kind),'by_license':dict(by_lic),'species_with_photos':len(species)},
 'fields':{'file':'path relative to assets/machu-picchu','category':'wildlife | vegetation | environment | archaeology','kind':'photo | cutout (background removed)','species':'common name, scientific name and iNaturalist taxon id, or null','location':'location slug from references/research/locations.json, or null','taken_near_machu_picchu':'species photos only: true if photographed within 12 km of the citadel','source_url':'page of the original (iNaturalist observation or Wikimedia Commons file page)','original_url':'full-resolution original','attribution':'credit line to show wherever the asset is used'},
 'assets':assets}
json.dump(manifest,open(PACK+'manifest.json','w'),indent=1,ensure_ascii=False)
with open(PACK+'manifest.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['file','category','kind','subject','scientific_name','location','taken_near_machu_picchu','description','source','source_url','license','license_url','attribution','width','height','note'])
    for a in assets: w.writerow([a['file'],a['category'],a['kind'],a['subject'],(a.get('species') or {}).get('scientific_name',''),a.get('location') or '',a.get('taken_near_machu_picchu',''),a['description'],a['source'],a['source_url'],a['license'],a.get('license_url') or '',a['attribution'],a['width'],a['height'],a.get('note','')])
# ---------- credits
with open(PACK+'CREDITS.md','w',encoding='utf-8') as f:
    f.write('# Credits\n\nEvery image in this pack, with its licence and credit line. Show the credit line wherever an image, or anything made from it, is used. Cutouts are derived works and carry the licence and credit of the photo they were cut from.\n\n')
    for cat in ['wildlife','vegetation','environment','archaeology']:
        f.write(f'## {cat.capitalize()}\n\n| File | Subject | Licence | Credit | Source |\n|---|---|---|---|---|\n')
        for a in assets:
            if a['category']==cat: f.write(f"| `{a['file']}` | {md(a['subject'])} | {md(a['license'])} | {md(a['attribution'])} | [source]({a['source_url']}) |\n")
        f.write('\n')
# ---------- species index and behaviour
GROUPS=[('birds','Birds','wildlife/birds'),('mammals_reptiles','Mammals, reptiles and amphibians',None),('invertebrates','Insects and spiders','wildlife/invertebrates'),('orchids','Orchids','vegetation/orchids'),('vegetation','Cloud-forest plants','vegetation/plants')]
rows={r[1]:r for r in A['species_rows']}
info={}
for folder,slug,common,sci,tid,nph,cut,hasres in A['species_rows']:
    info[slug]=json.load(open(PACK+f'{folder}/{slug}/info.json'))
def size_line(sz):
    if not sz: return ''
    parts=[]
    for k,l in [('length_cm','length'),('height_cm','height'),('wingspan_cm','wingspan'),('weight','weight')]:
        v=sz.get(k)
        if v: parts.append(f"{l} {v}"+(' cm' if k.endswith('_cm') and not re.search('[a-z]',str(v)) else ''))
    return '; '.join(parts)
with open(PACK+'references/species-index.md','w',encoding='utf-8') as f:
    f.write('# Species index\n\nOne row per species folder. "Local photos" counts photos taken within 12 km of the citadel out of all photos in the folder. Full facts are in each folder\'s `info.json` and in `references/research/`.\n\n')
    for cat,title in [('wildlife/birds','Birds'),('wildlife/mammals','Mammals'),('wildlife/reptiles-amphibians','Reptiles and amphibians'),('wildlife/invertebrates','Insects and spiders'),('vegetation/orchids','Orchids'),('vegetation/plants','Cloud-forest plants')]:
        f.write(f'## {title}\n\n| Species | Scientific name | Folder | Photos (local) | Cutout | Size | Where seen |\n|---|---|---|---|---|---|---|\n')
        for folder,slug,common,sci,tid,nph,cut,hasres in A['species_rows']:
            if folder!=cat: continue
            ph=[a for a in assets if a['file'].startswith(f'{folder}/{slug}/') and a['kind']=='photo' and a['source']=='iNaturalist']
            loc=sum(1 for a in ph if a.get('taken_near_machu_picchu')); r=info[slug].get('research') or {}
            f.write(f"| {md(common)} | *{md(sci)}* | `{folder}/{slug}` | {len(ph)} ({loc}) | {'yes' if cut else 'no'} | {md(size_line(r.get('size')))[:120]} | {md(', '.join(r.get('where_seen') or []))} |\n")
        f.write('\n')
with open(PACK+'references/behaviour-and-scale.md','w',encoding='utf-8') as f:
    f.write('# Natural behaviour, scale and sourced facts\n\nGenerated from `references/research/*.json`. Every fact there carries the URL it came from; this file is the readable summary. "Animation notes" are interpretation by the researcher, not sourced fact. Read `research-notes.md` for doubts and gaps before relying on any single number.\n\n')
    for key,title,_ in GROUPS:
        f.write(f'# {title}\n\n')
        for e in res[key]:
            f.write(f"## {md(e.get('common_name') or e['slug'])}" + (f" (*{md(e['scientific_name'])}*)" if e.get('scientific_name') else '') + '\n\n')
            if e.get('status_at_machu_picchu'): f.write(f"**At Machu Picchu:** {md(e['status_at_machu_picchu'])}\n\n")
            if e.get('where_seen'): f.write(f"**Where:** {', '.join(e['where_seen'])}\n\n")
            sl=size_line(e.get('size'))
            if sl: f.write(f"**Size:** {md(sl)}" + (f". {md(e['size'].get('notes'))}" if e['size'].get('notes') else '') + '\n\n')
            for k,l in [('elevation_range_m','Elevation (m)'),('habitat','Habitat'),('appearance','Appearance'),('seasonality','Season'),('conservation_status','Conservation')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            if e.get('behaviour'):
                f.write('**Behaviour:**\n\n'); [f.write(f"- {md(b)}\n") for b in e['behaviour']]; f.write('\n')
            if e.get('animation_notes'): f.write(f"**Animation notes (interpretation):** {md(e['animation_notes'])}\n\n")
            if e.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x['text'])} ([source]({x['source']}))\n") for x in e['facts']]; f.write('\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
# ---------- by location
where=collections.defaultdict(list)
for key,title,_ in GROUPS:
    for e in res[key]:
        for l in e.get('where_seen') or []: where[l].append((title,e.get('common_name') or e['slug'],e.get('scientific_name')))
with open(PACK+'references/by-location.md','w',encoding='utf-8') as f:
    f.write('# Everything by location\n\nFor each place: what it is, the photos in this pack, and the species recorded or reported there. Species placement inside the citadel is approximate: most sources and iNaturalist records do not resolve individual monuments (see `research-notes.md`). Full sourced entries, including features such as the Intihuatana stone and the fountains, are in `references/research/locations.json`.\n\n')
    for e in LOCS:
        if e['type']!='location' and e['slug']!='site-overview': continue
        s=e['slug']; f.write(f"## {md(e['name'])} (`{s}`)\n\n")
        c=e.get('coordinates') or {}
        if c.get('lat') is not None: f.write(f"**Coordinates:** {c['lat']}, {c['lng']} ([source]({c.get('source')}))\n\n")
        else: f.write("**Coordinates:** none sourced\n\n")
        if e.get('elevation_m'): f.write(f"**Elevation:** {md(e['elevation_m'])} m\n\n")
        for k,l in [('description','What it is'),('what_you_see_from_here','What you see'),('astronomy_and_light','Light and alignments'),('wildlife_and_plants_here','Wildlife and plants noted here'),('access','Access')]:
            if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
        feats=[x for x in LOCS if x.get('parent_location')==s and x['type']=='feature']
        if feats: f.write('**Features documented here:** '+', '.join(f"{md(x['name'])} (`{x['slug']}`)" for x in feats)+'\n\n')
        ph=[a for a in assets if a.get('location')==s]
        if ph:
            folders=sorted({os.path.dirname(a['file']) for a in ph}); f.write(f"**Photos in this pack:** {len(ph)} in "+', '.join(f'`{x}/`' for x in folders)+'\n\n')
        else: f.write("**Photos in this pack:** none\n\n")
        if where.get(s):
            f.write('**Species recorded or reported here:**\n\n')
            for t in dict.fromkeys(x[0] for x in where[s]):
                f.write(f"- {t}: "+', '.join(f"{md(n)}" for tt,n,sc in where[s] if tt==t)+'\n')
            f.write('\n')
    if where.get('sanctuary-wide'):
        f.write('## Seen throughout the sanctuary (`sanctuary-wide`)\n\n'+', '.join(md(n) for tt,n,sc in where['sanctuary-wide'])+'\n\n')
# ---------- atmosphere
at=res['atmosphere']
with open(PACK+'references/atmosphere.md','w',encoding='utf-8') as f:
    f.write('# Mist, light, weather and sound\n\nReadable version of `references/research/atmosphere.json`. "Scene notes" are interpretation. Photos are in `environment/`.\n\n')
    for k,title in [('climate','Climate'),('mist_and_cloud','Mist and cloud'),('sun_and_light','Sun and shifting light'),('rain_and_wind','Rain and wind'),('sound','Sound'),('night_sky','Night sky'),('visitor_conditions','Visitor conditions')]:
        x=at[k]; f.write(f"## {title}\n\n{md(x.get('summary'))}\n\n")
        if k=='climate' and x.get('monthly_table'):
            t=x['monthly_table']; f.write(f"{md(t.get('station'))} ([source]({t.get('source')}))\n\n| Month | Mean max °C | Mean min °C | Rain mm |\n|---|---|---|---|\n")
            for m in t['months']: f.write(f"| {m['month']} | {m.get('mean_max_c')} | {m.get('mean_min_c')} | {m.get('precip_mm')} |\n")
            f.write('\n')
        if x.get('facts'):
            f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(q['text'])} ([source]({q['source']}))\n") for q in x['facts']]; f.write('\n')
        if x.get('computed_not_sourced'): f.write('**Calculated, not sourced:** '+md(json.dumps(x['computed_not_sourced'],ensure_ascii=False))[:3000]+'\n\n')
        if x.get('scene_notes'): f.write(f"**Scene notes (interpretation):** {md(x['scene_notes'])}\n\n")
# ---------- sources
with open(PACK+'references/sources.md','w',encoding='utf-8') as f:
    f.write('# Sources\n\nEvery URL cited in the research files, by topic. Photo sources are in `manifest.json` and `CREDITS.md`.\n\n')
    for key,title in [('birds','Birds'),('mammals_reptiles','Mammals, reptiles and amphibians'),('invertebrates','Insects and spiders'),('orchids','Orchids'),('vegetation','Cloud-forest plants'),('locations','Places and archaeology')]:
        urls=sorted({u for e in res[key] for u in (e.get('sources') or [])}|{x['source'] for e in res[key] for x in (e.get('facts') or []) if x.get('source')})
        f.write(f'## {title} ({len(urls)})\n\n'+''.join(f'- {u}\n' for u in urls)+'\n')
    urls=sorted({q['source'] for x in at.values() for q in x.get('facts',[]) if q.get('source')})
    f.write(f'## Mist, light and weather ({len(urls)})\n\n'+''.join(f'- {u}\n' for u in urls)+'\n')
nf=sum(len(e.get('facts') or []) for k in ['birds','mammals_reptiles','invertebrates','orchids','vegetation','locations'] for e in res[k])+sum(len(x.get('facts',[])) for x in at.values())
tot=sum(os.path.getsize(os.path.join(dp,fn)) for dp,_,fs in os.walk(PACK) for fn in fs)
print(json.dumps({'assets':len(assets),'by_cat':by_cat,'by_kind':by_kind,'by_lic':by_lic,'facts':nf,'entries':{k:len(res[k]) for k in res if k!='atmosphere'},'MB':round(tot/1e6,1)},default=dict))
