import json,urllib.request,time
UA={'User-Agent':'living-globe-research/0.1'}
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
la,lo=-13.1631,-72.5450
out={}
for grp,n in [('Aves',45),('Mammalia',15),('Reptilia',8),('Amphibia',6),('Insecta',30),('Arachnida',5)]:
    j=get(f"https://api.inaturalist.org/v1/observations/species_counts?lat={la}&lng={lo}&radius=8&quality_grade=research&iconic_taxa={grp}&per_page={n}&locale=en")
    out[grp]=[(r['taxon'].get('preferred_common_name') or r['taxon']['name'],r['taxon']['name'],r['taxon']['id'],r['count']) for r in j['results']]
    print(grp,j['total_results']); print('  '+'; '.join(f"{c} [{s}] #{i} ({k})" for c,s,i,k in out[grp])); time.sleep(1.1)
# orchids (family Orchidaceae = 47217) and other plants
for label,q,n in [('Orchidaceae','taxon_id=47217',40),('Plantae_other','iconic_taxa=Plantae&without_taxon_id=47217',45)]:
    j=get(f"https://api.inaturalist.org/v1/observations/species_counts?lat={la}&lng={lo}&radius=8&quality_grade=research&{q}&per_page={n}&locale=en")
    out[label]=[(r['taxon'].get('preferred_common_name') or r['taxon']['name'],r['taxon']['name'],r['taxon']['id'],r['count']) for r in j['results']]
    print(label,j['total_results']); print('  '+'; '.join(f"{c} [{s}] #{i} ({k})" for c,s,i,k in out[label])); time.sleep(1.1)
json.dump(out,open('survey.json','w'),indent=1)
