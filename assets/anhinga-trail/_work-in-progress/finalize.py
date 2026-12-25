"""Step 5b: info.json per species, references/, manifest.json, manifest.csv, CREDITS.md, README.md."""
import json, os, csv, shutil, re, collections, datetime
SITE = '/home/claude/packs/anhinga-trail'; W = SITE + '/work'; PACK = SITE + '/pack'; R = SITE + '/research'
cfg = json.load(open(SITE + '/config.json'))
A = json.load(open(W + '/assembled.json')); assets = A['assets']; rows = A['species_rows']
NOTES = json.load(open(W + '/notes.json')) if os.path.exists(W + '/notes.json') else {}
today = '2026-12-25'
def md(s): return (str(s) if s is not None else '').replace('|', '/').replace('\n', ' ').strip()
def load(name):
    p = f'{R}/{name}.json'
    if not os.path.exists(p): return None
    try: return json.load(open(p))
    except Exception as e:
        print('UNREADABLE', name, repr(e)[:100]); return None
SPFILES = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']
res = {f: load(f) for f in SPFILES + ['place', 'atmosphere']}
missing = [f for f, v in res.items() if v is None]
os.makedirs(PACK + '/references/research', exist_ok=True)
for f, v in res.items():
    if v is not None: shutil.copy(f'{R}/{f}.json', f'{PACK}/references/research/{f}.json')
shutil.copy('/home/claude/packkit/RESEARCH-BRIEF.md', PACK + '/references/research/RESEARCH-BRIEF.md')
shutil.copy('/home/claude/packkit/PLACE-BRIEF.md', PACK + '/references/research/PLACE-BRIEF.md')
# ---------- match research to species: taxon id, then slug, then scientific name
by_tid, by_slug, by_sci = {}, {}, {}
for f in SPFILES:
    for e in res[f] or []:
        if not isinstance(e, dict): continue
        e['_file'] = f + '.json'
        if e.get('inat_taxon_id'): by_tid.setdefault(int(e['inat_taxon_id']), e)
        if e.get('slug'): by_slug.setdefault(e['slug'], e)
        if e.get('scientific_name'): by_sci.setdefault(e['scientific_name'].split(' (')[0].strip().lower(), e)
def find(r): return by_tid.get(r['taxon_id']) or by_slug.get(r['slug']) or by_sci.get(r['sci'].lower())
matched = set(); info = {}
for r in rows:
    e = find(r)
    if e: matched.add(id(e))
    ph = [a for a in assets if a['file'].startswith(r['folder'] + '/' + r['slug'] + '/') and a['kind'] == 'photo']
    inf = {'slug': r['slug'], 'common_name': r['common'], 'scientific_name': r['sci'], 'inat_taxon_id': r['taxon_id'], 'inat_url': f"https://www.inaturalist.org/taxa/{r['taxon_id']}",
           'folder': f"{r['folder']}/{r['slug']}", 'group': r['group'],
           'research_grade_records_within_%d_km' % cfg['near_km']: r['local_records'], 'openly_licensed_observations': r['open_licence_obs'],
           'photos': [{'file': a['file'].split('/')[-1], 'taken_near_site': a['taken_near_site'], 'km_from_site': a['taken_at'].get('km_from_site'), 'place': a['taken_at'].get('place'), 'date': a['taken_at'].get('date'),
                       'license': a['license'], 'attribution': a['attribution'], 'source_url': a['source_url'], 'original_url': a['original_url'], **({'note': a['note']} if a.get('note') else {})} for a in ph],
           'cutouts': [{**c, 'file': c['file'].split('/')[-1], 'derived_from': (c['derived_from'].split('/')[-1] if c['derived_from'] and not c['derived_from'].startswith('http') else c['derived_from'])} for c in r['cutouts']],
           'photo_note': r.get('note'),
           'more_openly_licensed_photos': r['more'],
           'research': {k: v for k, v in e.items() if not k.startswith('_')} if e else None, 'research_file': ('references/research/' + e['_file']) if e else None}
    txt = json.dumps({k: v for k, v in inf.items() if k != 'more_openly_licensed_photos'}, indent=1, ensure_ascii=False)
    more_txt = '[\n' + ',\n'.join('  ' + json.dumps(m, ensure_ascii=False) for m in inf['more_openly_licensed_photos']) + '\n ]'   # one link per line keeps the file small
    txt = txt[:txt.rindex('}')].rstrip() + ',\n "more_openly_licensed_photos": ' + more_txt + '\n}\n'
    open(f"{PACK}/{r['folder']}/{r['slug']}/info.json", 'w', encoding='utf-8').write(txt); json.loads(txt); info[r['slug']] = inf
unmatched_research = [(e.get('slug'), e['_file']) for f in SPFILES for e in (res[f] or []) if isinstance(e, dict) and id(e) not in matched]
no_research = [r['slug'] for r in rows if not info[r['slug']]['research']]
# ---------- manifest
by_cat = collections.Counter(a['category'] for a in assets); by_kind = collections.Counter(a['kind'] for a in assets); by_lic = collections.Counter(a['license'] for a in assets)
manifest = {'pack': cfg['slug'], 'title': 'Anhinga Trail research and asset pack for Living globe', 'site': {'name': cfg['name'], 'region': cfg['region'], 'continent': cfg['continent'], 'lat': cfg['lat'], 'lng': cfg['lng'], 'near_km': cfg['near_km'], 'region_km': cfg['region_km']},
            'generated': today, 'root': 'assets/' + cfg['slug'],
            'licence_policy': 'Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial (NC) and no-derivatives (ND) licences were excluded. Every asset keeps its own licence and attribution below; CC BY-SA assets and anything derived from them must stay under CC BY-SA.',
            'counts': {'assets': len(assets), 'by_category': dict(by_cat), 'by_kind': dict(by_kind), 'by_license': dict(by_lic), 'species_folders': len(rows), 'species_with_photos': sum(1 for r in rows if r['photos']),
                       'species_with_cutouts': sum(1 for r in rows if r['cutouts']), 'cutouts': sum(len(r['cutouts']) for r in rows)},
            'fields': {'file': 'path relative to assets/' + cfg['slug'], 'category': 'wildlife | vegetation | environment | features', 'group': 'second folder level', 'kind': 'photo | cutout (background removed, transparent WebP)',
                       'pose': 'cutouts only: standing, walking, perched, flying, swimming, basking and so on', 'faces': 'cutouts only: left | right | front | back | up | down (which way the animal faces in the image)',
                       'species': 'common name, scientific name and iNaturalist taxon id, or null', 'location': 'site photos: location slug from references/research/place.json, or null',
                       'taken_near_site': 'true if photographed within %d km of the trail (site photos: true if taken at Royal Palm / Anhinga Trail)' % cfg['near_km'], 'taken_at': 'place, coordinates, distance from the site centre and date',
                       'source_url': 'page of the original (iNaturalist observation or Wikimedia Commons file page)', 'original_url': 'full-resolution original', 'attribution': 'credit line to show wherever the asset is used',
                       'derived_from': 'cutouts: the reference photo in this pack it was cut from, or the original URL if that photo is not in the pack'},
            'assets': assets}
json.dump(manifest, open(PACK + '/manifest.json', 'w'), indent=1, ensure_ascii=False)
COLS = ['file', 'category', 'group', 'kind', 'pose', 'faces', 'subject', 'scientific_name', 'inat_taxon_id', 'location', 'taken_near_site', 'taken_place', 'taken_lat', 'taken_lng', 'km_from_site', 'taken_date', 'description', 'source', 'source_url', 'original_url',
        'license', 'license_url', 'attribution', 'author', 'width', 'height', 'modifications', 'derived_from', 'note']
with open(PACK + '/manifest.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(COLS)
    for a in assets:
        sp = a.get('species') or {}; t = a.get('taken_at') or {}
        w.writerow([a['file'], a['category'], a['group'], a['kind'], a.get('pose') or '', a.get('faces') or '', a['subject'], sp.get('scientific_name', ''), sp.get('inat_taxon_id', ''), a.get('location') or '', a.get('taken_near_site', ''),
                    t.get('place') or '', t.get('lat') if t.get('lat') is not None else '', t.get('lng') if t.get('lng') is not None else '', t.get('km_from_site') if t.get('km_from_site') is not None else '', t.get('date') or '',
                    a['description'], a['source'], a['source_url'], a['original_url'], a['license'], a.get('license_url') or '', a['attribution'], a['author'], a['width'], a['height'], a['modifications'], a.get('derived_from') or '', a.get('note', '')])
# ---------- credits
with open(PACK + '/CREDITS.md', 'w', encoding='utf-8') as f:
    f.write('# Credits\n\nEvery image in this pack, with its licence and credit line. Show the credit line wherever an image, or anything made from it, is used. Cutouts are derived works and carry the licence and credit of the photo they were cut from.\n\n')
    for cat in ['wildlife', 'vegetation', 'environment', 'features']:
        f.write(f'## {cat.capitalize()}\n\n| File | Subject | Licence | Credit | Source |\n|---|---|---|---|---|\n')
        for a in assets:
            if a['category'] == cat: f.write(f"| `{a['file']}` | {md(a['subject'])} | {md(a['license'])} | {md(a['attribution'])} | [source]({a['source_url']}) |\n")
        f.write('\n')
# ---------- species index
def size_line(sz):
    if not isinstance(sz, dict): return ''
    parts = []
    for k, l in [('length_cm', 'length'), ('height_cm', 'height'), ('wingspan_cm', 'wingspan'), ('weight', 'weight')]:
        v = sz.get(k)
        if v not in (None, '', []): parts.append(f"{l} {v}" + (' cm' if k.endswith('_cm') and not re.search('[a-z]', str(v)) else ''))
    return '; '.join(parts)
TITLES = [('wildlife/birds', 'Birds'), ('wildlife/mammals', 'Mammals'), ('wildlife/reptiles-amphibians', 'Reptiles and amphibians'), ('wildlife/fish', 'Fish'), ('wildlife/invertebrates', 'Insects'),
          ('wildlife/marine-and-other', 'Snails and millipedes'), ('vegetation/plants', 'Plants'), ('vegetation/fungi-and-lichens', 'Fungi and lichens')]
with open(PACK + '/references/species-index.md', 'w', encoding='utf-8') as f:
    f.write(f'# Species index\n\nOne row per species folder. "Photos (near)" is the number of reference photos and how many of them were taken within {cfg["near_km"]} km of the trail. "Records" is the number of research-grade iNaturalist observations within {cfg["near_km"]} km. Cutouts are listed by pose and the direction the animal faces. Full facts are in each folder\'s `info.json` and in `references/research/`.\n\n')
    for folder, title in TITLES:
        rs = [r for r in rows if r['folder'] == folder]
        if not rs: continue
        animal = folder.startswith('wildlife')
        f.write(f'## {title}\n\n| Species | Scientific name | Folder | Records | Photos (near) |' + (' Cutouts |' if animal else '') + ' Size | Habitat zones |\n|---|---|---|---|---|' + ('---|' if animal else '') + '---|---|\n')
        for r in rs:
            e = info[r['slug']].get('research') or {}
            cu = ', '.join(f"{c['pose']} ({c['faces']})" for c in r['cutouts']) or 'none'
            f.write(f"| {md(r['common'])} | *{md(r['sci'])}* | `{r['folder']}/{r['slug']}` | {r['local_records']} | {len(r['photos'])} ({r['photos_near']}) |" + (f" {cu} |" if animal else '') + f" {md(size_line(e.get('size')))[:110]} | {md(', '.join(e.get('habitat_zones') or []))} |\n")
        f.write('\n')
# ---------- behaviour and scale
def lst(v): return v if isinstance(v, list) else ([v] if v else [])
with open(PACK + '/references/behaviour-and-scale.md', 'w', encoding='utf-8') as f:
    f.write('# Natural behaviour, scale and sourced facts\n\nGenerated from `references/research/*.json`. Every fact there carries the URL it came from; this file is the readable summary. "Animation notes" are the researcher\'s interpretation, not sourced fact. Read `research-notes.md` for doubts and gaps before relying on any single number.\n\n')
    for key, title in [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles, amphibians and fish'), ('animals_invertebrates', 'Insects, snails and millipedes'), ('plants', 'Plants, fungi and lichens')]:
        if res[key] is None:
            f.write(f'# {title}\n\nThe research file `{key}.json` was not delivered in time; see `research-notes.md`.\n\n'); continue
        f.write(f'# {title}\n\n')
        for e in res[key]:
            if not isinstance(e, dict): continue
            f.write(f"## {md(e.get('common_name') or e.get('slug'))}" + (f" (*{md(e['scientific_name'])}*)" if e.get('scientific_name') else '') + '\n\n')
            if e.get('status_at_site'): f.write(f"**At the Anhinga Trail:** {md(e['status_at_site'])}\n\n")
            if e.get('where_seen'): f.write(f"**Where seen:** {md('; '.join(map(str, lst(e['where_seen']))))}\n\n")
            if e.get('habitat_zones'): f.write(f"**Place it in:** {', '.join(lst(e['habitat_zones']))}\n\n")
            sl = size_line(e.get('size'))
            if sl or (isinstance(e.get('size'), dict) and e['size'].get('notes')): f.write(f"**Size:** {md(sl)}" + (f". {md(e['size'].get('notes'))}" if e['size'].get('notes') else '') + '\n\n')
            for k, l in [('elevation_or_depth_range', 'Elevation or depth'), ('habitat', 'Habitat'), ('appearance', 'Appearance'), ('seasonality', 'Season'), ('conservation_status', 'Conservation')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            if e.get('behaviour'):
                f.write('**Behaviour:**\n\n'); [f.write(f"- {md(b)}\n") for b in lst(e['behaviour'])]; f.write('\n')
            if e.get('animation_notes'): f.write(f"**Animation notes (interpretation):** {md(e['animation_notes'])}\n\n")
            if e.get('facts'):
                f.write('**Sourced facts:**\n\n')
                for x in e['facts']:
                    if isinstance(x, dict): f.write(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n")
                f.write('\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
# ---------- place and features
place = res['place'] or []
with open(PACK + '/references/place-and-features.md', 'w', encoding='utf-8') as f:
    f.write('# The place: locations and features\n\nReadable version of `references/research/place.json`. The location slugs are the ones used in `manifest.json` (`location`) and, where a folder exists, in `features/` and `environment/`. Coordinates are given only where a source had them.\n\n')
    if not place: f.write('The place research file was not delivered in time; see `research-notes.md`.\n\n')
    for e in place:
        if not isinstance(e, dict): continue
        s = e.get('slug'); f.write(f"## {md(e.get('name'))} (`{s}`, {e.get('type')})\n\n")
        if e.get('other_names'): f.write(f"**Also called:** {md(', '.join(lst(e['other_names'])))}\n\n")
        if e.get('parent_location'): f.write(f"**Part of:** `{e['parent_location']}`\n\n")
        c = e.get('coordinates') or {}
        if c.get('lat') is not None: f.write(f"**Coordinates:** {c['lat']}, {c['lng']} ([source]({c.get('source')}))\n\n")
        if e.get('elevation_m') is not None: f.write(f"**Elevation:** {md(e['elevation_m'])} m\n\n")
        for k, l in [('description', 'What it is'), ('dimensions', 'Dimensions'), ('what_you_see_from_here', 'What you see'), ('light_and_season', 'Light and season'), ('wildlife_and_plants_here', 'Wildlife and plants noted here'), ('access', 'Access')]:
            if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
        ph = [a for a in assets if a.get('location') == s]
        if ph: f.write(f"**Photos in this pack:** {len(ph)} in " + ', '.join(f'`{x}/`' for x in sorted({os.path.dirname(a['file']) for a in ph})) + '\n\n')
        if e.get('facts'):
            f.write('**Sourced facts:**\n\n')
            for x in e['facts']:
                if isinstance(x, dict): f.write(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n")
            f.write('\n')
        if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
    f.write('## Site photo folders\n\n| Folder | Photos | Location slug |\n|---|---|---|\n')
    fold = collections.OrderedDict()
    for a in assets:
        if a['source'] == 'Wikimedia Commons': fold.setdefault(os.path.dirname(a['file']), []).append(a)
    for k, v in fold.items(): f.write(f"| `{k}/` | {len(v)} | {', '.join(sorted({x['location'] for x in v if x.get('location')})) or 'none'} |\n")
# ---------- atmosphere
at = res['atmosphere'] or {}
with open(PACK + '/references/atmosphere.md', 'w', encoding='utf-8') as f:
    f.write('# Climate, water, sky, light, seasons and sound\n\nReadable version of `references/research/atmosphere.json`. "Scene notes" are interpretation. Photos are in `environment/`.\n\n')
    if not at: f.write('The atmosphere research file was not delivered in time; see `research-notes.md`.\n\n')
    names = {'climate': 'Climate', 'water': 'Water', 'sky_and_weather': 'Sky and weather', 'sun_and_light': 'Sun and light', 'seasonal_calendar': 'Seasonal calendar', 'sound': 'Sound', 'visitor_conditions': 'Visitor conditions'}
    for k in list(names) + [k for k in at if k not in names]:
        x = at.get(k)
        if not isinstance(x, dict): continue
        f.write(f"## {names.get(k, k)}\n\n{md(x.get('summary'))}\n\n")
        t = x.get('monthly_table')
        if isinstance(t, dict) and t.get('months'):
            ms = [m for m in t['months'] if isinstance(m, dict)]
            if ms:
                cols = [c for c in ms[0].keys()]
                f.write(f"{md(t.get('station'))} ([source]({t.get('source')}))\n\n| " + ' | '.join(cols) + ' |\n|' + '---|' * len(cols) + '\n')
                for m in ms: f.write('| ' + ' | '.join(md(m.get(c)) for c in cols) + ' |\n')
                f.write('\n')
        if x.get('facts'):
            f.write('**Sourced facts:**\n\n')
            for q in x['facts']:
                if isinstance(q, dict): f.write(f"- {md(q.get('text'))} ([source]({q.get('source')}))\n")
            f.write('\n')
        for kk, v in x.items():
            if kk in ('summary', 'facts', 'scene_notes', 'monthly_table', 'computed_not_sourced'): continue
            f.write(f"**{kk.replace('_', ' ').capitalize()}:** {md(json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v)[:3000]}\n\n")
        if x.get('computed_not_sourced'): f.write('**Calculated, not sourced:** ' + md(json.dumps(x['computed_not_sourced'], ensure_ascii=False) if not isinstance(x['computed_not_sourced'], str) else x['computed_not_sourced'])[:3000] + '\n\n')
        if x.get('scene_notes'): f.write(f"**Scene notes (interpretation):** {md(x['scene_notes'])}\n\n")
# ---------- sources
def urls_of(entries):
    u = set()
    for e in entries or []:
        if not isinstance(e, dict): continue
        u |= {s for s in lst(e.get('sources')) if isinstance(s, str)}
        u |= {x['source'] for x in e.get('facts') or [] if isinstance(x, dict) and x.get('source')}
    return sorted(u)
nf = {}
with open(PACK + '/references/sources.md', 'w', encoding='utf-8') as f:
    f.write('# Sources\n\nEvery URL cited in the research files, by topic. Photo sources are in `manifest.json` and `CREDITS.md`.\n\n')
    for key, title in [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles, amphibians and fish'), ('animals_invertebrates', 'Insects, snails and millipedes'), ('plants', 'Plants, fungi and lichens'), ('place', 'Place and features')]:
        if res[key] is None: f.write(f'## {title}\n\nNot delivered.\n\n'); continue
        u = urls_of(res[key]); nf[key] = sum(len(e.get('facts') or []) for e in res[key] if isinstance(e, dict))
        f.write(f'## {title} ({len(u)})\n\n' + ''.join(f'- {x}\n' for x in u) + '\n')
    if at:
        u = sorted({q['source'] for x in at.values() if isinstance(x, dict) for q in x.get('facts') or [] if isinstance(q, dict) and q.get('source')})
        nf['atmosphere'] = sum(len(x.get('facts') or []) for x in at.values() if isinstance(x, dict))
        f.write(f'## Climate, water, sky, light and sound ({len(u)})\n\n' + ''.join(f'- {x}\n' for x in u) + '\n')
# ---------- research notes
with open(PACK + '/references/research-notes.md', 'w', encoding='utf-8') as f:
    f.write('# Research notes: doubts, gaps and things to check\n\nRead this before relying on a number or placing a species. The first part is the pack lead\'s summary; the second part lists every researcher\'s own confidence note.\n\n')
    f.write(NOTES.get('research_notes_summary', '') + '\n\n')
    if missing: f.write('## Research files not delivered\n\n' + ''.join(f'- `{m}.json`\n' for m in missing) + '\n')
    if no_research: f.write('## Species folders with no research entry\n\n' + ', '.join(f'`{s}`' for s in no_research) + '\n\n')
    if unmatched_research: f.write('## Research entries that match no species folder\n\n' + ', '.join(f'`{s}` ({fl})' for s, fl in unmatched_research) + '\n\n')
    f.write("## Researchers' confidence notes, entry by entry\n\n")
    for key, title in [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles, amphibians and fish'), ('animals_invertebrates', 'Insects, snails and millipedes'), ('plants', 'Plants, fungi and lichens'), ('place', 'Place and features')]:
        if res[key] is None: continue
        f.write(f'### {title}\n\n')
        for e in res[key]:
            if isinstance(e, dict) and e.get('confidence_notes'): f.write(f"- **{md(e.get('common_name') or e.get('name') or e.get('slug'))}:** {md(e['confidence_notes'])}\n")
        f.write('\n')
    if at:
        f.write('### Atmosphere\n\n')
        for k, x in at.items():
            if isinstance(x, dict) and x.get('confidence_notes'): f.write(f"- **{k}:** {md(x['confidence_notes'])}\n")
        f.write('\n')
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
stats = {'assets': len(assets), 'by_cat': dict(by_cat), 'by_kind': dict(by_kind), 'by_lic': dict(by_lic), 'facts': nf, 'facts_total': sum(nf.values()),
         'entries': {k: (len(v) if v is not None else None) for k, v in res.items()}, 'missing_research': missing, 'no_research': no_research, 'unmatched_research': unmatched_research,
         'species': len(rows), 'species_with_photos': sum(1 for r in rows if r['photos']), 'species_photos': sum(len(r['photos']) for r in rows), 'species_photos_near': sum(r['photos_near'] for r in rows),
         'animals': sum(1 for r in rows if r['folder'].startswith('wildlife')), 'animals_with_cutouts': sum(1 for r in rows if r['cutouts']), 'cutouts': sum(len(r['cutouts']) for r in rows),
         'site_photos': sum(1 for a in assets if a['source'] == 'Wikimedia Commons'), 'more_links': sum(len(r['more']) for r in rows), 'MB_before_readme': round(tot / 1e6, 2)}
json.dump(stats, open(W + '/stats.json', 'w'), indent=1)
print(json.dumps(stats, indent=1))
