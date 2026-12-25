"""Step 5b: manifest.json, manifest.csv, CREDITS.md and references/ from assembled.json and the research files. README.md and research-notes.md are written by sb_readme.py."""
import json, os, csv, shutil, re, collections
SITE = '/home/claude/packs/sungei-buloh/'; W = SITE + 'work/'; PACK = SITE + 'pack/'; R = SITE + 'research/'
A = json.load(open(W + 'data/assembled.json')); assets = A['assets']; rows = A['species_rows']
cfg = json.load(open(SITE + 'config.json'))
RF = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants', 'place', 'atmosphere']
os.makedirs(PACK + 'references/research', exist_ok=True)
res = {}
for f in RF:
    p = R + f + '.json'
    if os.path.exists(p):
        shutil.copy(p, PACK + 'references/research/' + f + '.json'); res[f] = json.load(open(p))
for b in ['RESEARCH-BRIEF.md', 'PLACE-BRIEF.md']:
    shutil.copy('/home/claude/packkit/' + b, PACK + 'references/research/' + b)
for f in ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']:
    res[f] = [e for e in res.get(f, []) if not is_stub(e)]
def is_stub(e):
    """A research entry that is only a placeholder: marked PLACEHOLDER or PENDING, or with no name or no content."""
    if not isinstance(e, dict): return True
    if any(k in e for k in ('PLACEHOLDER', 'PENDING')): return True
    if any(isinstance(v, str) and v.strip().upper() in ('PENDING', 'PLACEHOLDER', 'TODO') for v in e.values()): return True
    if not e.get('scientific_name'): return True
    return not (e.get('facts') or e.get('behaviour') or e.get('appearance'))
def md(s): return (str(s) if s is not None else '').replace('|', '/').replace('\n', ' ').strip()
today = '2026-12-24'
# ---------- manifest
by_cat = collections.Counter(a['category'] for a in assets); by_kind = collections.Counter(a['kind'] for a in assets); by_lic = collections.Counter(a['license'] for a in assets)
manifest = {'pack': 'sungei-buloh', 'title': 'Sungei Buloh Wetland Reserve research and asset pack for Living globe', 'generated': today, 'root': 'assets/sungei-buloh',
 'site': {'name': cfg['name'], 'region': cfg['region'], 'lat': cfg['lat'], 'lng': cfg['lng'], 'near_km': cfg['near_km'], 'region_km': cfg['region_km']},
 'licence_policy': 'Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial (NC) and no-derivatives (ND) licences were excluded. Every file keeps its own licence and attribution below; CC BY-SA files and anything derived from them (including cutouts) must stay under CC BY-SA.',
 'counts': {'image_files': len(assets), 'by_category': dict(by_cat), 'by_kind': dict(by_kind), 'by_license': dict(by_lic), 'species_folders': len(rows), 'species_with_photos': sum(1 for r in rows if r['photos']), 'animals_with_cutouts': sum(1 for r in rows if r['cutouts'])},
 'fields': {'file': 'path relative to assets/sungei-buloh', 'category': 'wildlife | vegetation | environment | features', 'group': 'species group (birds, mammals, ...) or, for site photos, the folder name',
  'kind': 'photo | cutout (background removed, transparent WebP)', 'pose': 'cutouts only: the pose shown', 'faces': 'cutouts only: which way the animal faces in the image (left | right | front)',
  'subject': 'what the image shows', 'species': 'common name, scientific name and iNaturalist taxon id, or null for site photos', 'location': 'site photos: location slug from references/research/place.json, or null',
  'taken_near_site': 'species photos: true if the observation has open coordinates within 3 km of the reserve centre; site photos: true if taken at the reserve', 'taken_at': 'place, coordinates if public, distance from the reserve centre, date',
  'description': 'what the file is', 'source': 'iNaturalist | Wikimedia Commons', 'source_url': 'the iNaturalist observation or the Commons file page', 'original_url': 'full-resolution original',
  'license': 'licence short name', 'license_url': 'licence deed', 'attribution': 'credit line to show wherever the file is used', 'author': 'iNaturalist login or Commons author',
  'width': 'pixels', 'height': 'pixels', 'modifications': 'what was changed from the original', 'derived_from': 'cutouts only: the reference photo in this pack that the cutout was made from', 'note': 'known problems, where there are any'},
 'assets': assets}
json.dump(manifest, open(PACK + 'manifest.json', 'w'), indent=1, ensure_ascii=False)
COLS = ['file', 'category', 'group', 'kind', 'pose', 'faces', 'subject', 'common_name', 'scientific_name', 'inat_taxon_id', 'location', 'taken_near_site', 'taken_place', 'taken_lat', 'taken_lng', 'taken_date', 'description', 'source', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'author', 'width', 'height', 'modifications', 'derived_from', 'note']
with open(PACK + 'manifest.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(COLS)
    for a in assets:
        sp = a.get('species') or {}; t = a.get('taken_at') or {}
        w.writerow([a['file'], a['category'], a['group'], a['kind'], a.get('pose', ''), a.get('faces', ''), a['subject'], sp.get('common_name', ''), sp.get('scientific_name', ''), sp.get('inat_taxon_id', ''), a.get('location') or '',
                    a.get('taken_near_site', ''), t.get('place') or '', t.get('lat') if t.get('lat') is not None else '', t.get('lng') if t.get('lng') is not None else '', t.get('date') or '', a['description'], a['source'], a['source_url'], a['original_url'],
                    a['license'], a.get('license_url') or '', a['attribution'], a.get('author') or '', a['width'], a['height'], a.get('modifications', ''), a.get('derived_from') or '', a.get('note', '')])
# ---------- credits
with open(PACK + 'CREDITS.md', 'w', encoding='utf-8') as f:
    f.write('# Credits\n\nEvery image in this pack, with its licence and credit line. Show the credit line wherever an image, or anything made from it, is used. Cutouts are derived works and carry the licence and credit of the photo they were cut from. Species photos come from iNaturalist observations; site photos come from Wikimedia Commons.\n\n')
    for cat, title in [('wildlife', 'Wildlife'), ('vegetation', 'Vegetation'), ('features', 'Features'), ('environment', 'Environment')]:
        f.write(f'## {title}\n\n| File | Subject | Licence | Credit | Source |\n|---|---|---|---|---|\n')
        for a in assets:
            if a['category'] == cat: f.write(f"| `{a['file']}` | {md(a['subject'])} | {md(a['license'])} | {md(a['attribution'])} | [source]({a['source_url']}) |\n")
        f.write('\n')
# ---------- species index
info = {r['slug']: json.load(open(PACK + f"{r['folder']}/{r['slug']}/info.json")) for r in rows}
def size_line(sz):
    if not sz: return ''
    parts = []
    for k, l in [('length_cm', 'length'), ('height_cm', 'height'), ('wingspan_cm', 'wingspan'), ('weight', 'weight')]:
        v = sz.get(k)
        if v not in (None, ''): parts.append(f"{l} {v}" + (' cm' if k.endswith('_cm') and not re.search('[a-z]', str(v)) else ''))
    return '; '.join(parts)
GROUPS = [('wildlife/birds', 'Birds'), ('wildlife/mammals', 'Mammals'), ('wildlife/reptiles-amphibians', 'Reptiles'), ('wildlife/fish', 'Fish'), ('wildlife/invertebrates', 'Insects and spiders'), ('wildlife/marine-and-other', 'Crabs, snails and horseshoe crab (the two Lissachatina species are land snails)'), ('vegetation/plants', 'Plants'), ('vegetation/fungi-and-lichens', 'Fungi')]
with open(PACK + 'references/species-index.md', 'w', encoding='utf-8') as f:
    f.write('# Species index\n\nOne row per species folder. "Records" is the number of research-grade iNaturalist observations within 3 km of the reserve centre when the list was drawn up. "Photos (near)" counts reference photos in the folder and, in brackets, how many were taken within 3 km with public coordinates. "Cutouts" lists the pose and the way the animal faces. Full facts are in each folder\'s `info.json` and in `references/research/`.\n\n')
    for cat, title in GROUPS:
        rr = [r for r in rows if r['folder'] == cat]
        if not rr: continue
        f.write(f'## {title}\n\n| Species | Kind | Scientific name | Folder | Records | Photos (near) | Cutouts | Size | Zones |\n|---|---|---|---|---|---|---|---|---|\n')
        for r in rr:
            e = info[r['slug']].get('research') or {}
            cu = ', '.join(f'{p} ({fc})' for p, fc in r['cutouts']) or ('none' if cat.startswith('wildlife') else 'n/a')
            f.write(f"| {md(r['common'])} | {r.get('kind', '')} | *{md(r['sci'])}* | `{r['folder']}/{r['slug']}` | {r.get('local_records') or ''} | {r['photos']} ({r['near_photos']}) | {cu} | {md(size_line(e.get('size')))[:110]} | {md(', '.join(e.get('habitat_zones') or []))} |\n")
        f.write('\n')
# ---------- behaviour and scale
SEC = [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles and fish'), ('animals_invertebrates', 'Insects, spiders, crabs, snails and horseshoe crab'), ('plants', 'Plants and fungi')]
with open(PACK + 'references/behaviour-and-scale.md', 'w', encoding='utf-8') as f:
    f.write('# Natural behaviour, scale and sourced facts\n\nGenerated from `references/research/*.json`. Every fact there carries the URL it came from; this file is the readable version. "Animation notes" are the researcher\'s interpretation, not sourced fact. Read `research-notes.md` for doubts and gaps before relying on any single number.\n\n')
    for key, title in SEC:
        if not res.get(key): continue
        f.write(f'# {title}\n\n')
        for e in res[key]:
            f.write(f"## {md(e.get('common_name') or e['slug'])} (*{md(e['scientific_name'])}*)\n\n")
            ln = [f"{x.get('name')} ({x.get('language')})" for x in (e.get('local_names') or []) if x.get('name')]
            if ln: f.write(f"**Local names:** {md(', '.join(ln))}\n\n")
            if e.get('status_at_site'): f.write(f"**At Sungei Buloh:** {md(e['status_at_site'])}\n\n")
            if e.get('where_seen'): f.write('**Where seen:**\n\n' + ''.join(f'- {md(x)}\n' for x in e['where_seen']) + '\n')
            if e.get('habitat_zones'): f.write(f"**Place it in:** {', '.join('`' + z + '`' for z in e['habitat_zones'])}\n\n")
            sl = size_line(e.get('size'))
            if sl or (e.get('size') or {}).get('notes'): f.write(f"**Size:** {md(sl)}" + (f". {md(e['size'].get('notes'))}" if (e.get('size') or {}).get('notes') else '') + '\n\n')
            for k, l in [('habitat', 'Habitat'), ('elevation_or_depth_range', 'Elevation or depth'), ('appearance', 'Appearance'), ('seasonality', 'Season'), ('conservation_status', 'Conservation')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            if e.get('behaviour'): f.write('**Behaviour:**\n\n' + ''.join(f'- {md(b)}\n' for b in e['behaviour']) + '\n')
            if e.get('animation_notes'): f.write(f"**Animation notes (interpretation):** {md(e['animation_notes'])}\n\n")
            if e.get('facts'): f.write('**Sourced facts:**\n\n' + ''.join(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n" for x in e['facts']) + '\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
# ---------- place and features
place = res.get('place', [])
with open(PACK + 'references/place-and-features.md', 'w', encoding='utf-8') as f:
    f.write('# The place and its features\n\nReadable version of `references/research/place.json`: the reserve as a whole, each place a visitor can stand or walk, and notable built or natural features. Location slugs are the same in the research files, the manifest (`location`) and the `features/` folder names. Coordinates are given only where a source had them.\n\n')
    for typ, title in [('overview', 'Overview'), ('location', 'Places to stand or walk'), ('feature', 'Features')]:
        f.write(f'# {title}\n\n')
        for e in place:
            if e.get('type') != typ: continue
            s = e['slug']; f.write(f"## {md(e['name'])} (`{s}`)\n\n")
            if e.get('other_names'): f.write(f"**Also called:** {md('; '.join(e['other_names']))}\n\n")
            if e.get('parent_location'): f.write(f"**Part of:** `{e['parent_location']}`\n\n")
            c = e.get('coordinates') or {}
            f.write(f"**Coordinates:** {c['lat']}, {c['lng']} ([source]({c.get('source')}))\n\n" if c.get('lat') is not None else '**Coordinates:** none sourced\n\n')
            if e.get('elevation_m') is not None: f.write(f"**Elevation:** {md(e['elevation_m'])} m\n\n")
            for k, l in [('description', 'What it is'), ('dimensions', 'Dimensions'), ('what_you_see_from_here', 'What you see'), ('light_and_season', 'Light, season and tide'), ('wildlife_and_plants_here', 'Wildlife and plants noted here'), ('access', 'Access')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            ph = [a for a in assets if a.get('location') == s]
            if ph: f.write(f"**Photos in this pack:** {len(ph)} in " + ', '.join(f'`{x}/`' for x in sorted({os.path.dirname(a['file']) for a in ph})) + '\n\n')
            else: f.write('**Photos in this pack:** none\n\n')
            if e.get('facts'): f.write('**Sourced facts:**\n\n' + ''.join(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n" for x in e['facts']) + '\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
# ---------- atmosphere
at = res.get('atmosphere', {})
TITLES = [('climate', 'Climate'), ('water', 'Tides and water'), ('sky_and_weather', 'Sky and weather'), ('sun_and_light', 'Sun and light'), ('seasonal_calendar', 'Seasonal calendar'), ('sound', 'Sound'), ('visitor_conditions', 'Visitor conditions')]
with open(PACK + 'references/atmosphere.md', 'w', encoding='utf-8') as f:
    f.write('# Tides, light, weather and sound\n\nReadable version of `references/research/atmosphere.json`. "Scene notes" are the researcher\'s interpretation. Photos are in `environment/`.\n\n')
    for k, title in TITLES + [(k, k.replace('_', ' ').capitalize()) for k in at if k not in dict(TITLES)]:
        x = at.get(k)
        if not isinstance(x, dict): continue
        f.write(f"## {title}\n\n{md(x.get('summary'))}\n\n")
        t = x.get('monthly_table')
        if t and t.get('months'):
            cols = [c for c in t['months'][0].keys() if c != 'month']
            f.write(f"{md(t.get('station'))}" + (f", {md(t.get('period'))}" if t.get('period') else '') + f" ([source]({t.get('source')}))\n\n| Month | " + ' | '.join(c.replace('_', ' ') for c in cols) + ' |\n|---|' + '---|' * len(cols) + '\n')
            for m in t['months']: f.write(f"| {m.get('month')} | " + ' | '.join(md(m.get(c)) for c in cols) + ' |\n')
            f.write('\n')
        if x.get('months'):
            f.write('| Month | What changes |\n|---|---|\n' + ''.join(f"| {md(m.get('month'))} | {md(m.get('notes'))} |\n" for m in x['months']) + '\n')
        if x.get('facts'): f.write('**Sourced facts:**\n\n' + ''.join(f"- {md(q.get('text'))} ([source]({q.get('source')}))\n" for q in x['facts']) + '\n')
        if x.get('computed_not_sourced'): f.write('**Calculated or reasoned, not sourced:** ' + md(x['computed_not_sourced'] if isinstance(x['computed_not_sourced'], str) else json.dumps(x['computed_not_sourced'], ensure_ascii=False)) + '\n\n')
        if x.get('scene_notes'): f.write(f"**Scene notes (interpretation):** {md(x['scene_notes'])}\n\n")
# ---------- sources
def urls_of(entries):
    u = set()
    for e in entries:
        for s in e.get('sources') or []:
            if isinstance(s, str): u.add(s)
        for x in e.get('facts') or []:
            if x.get('source'): u.add(x['source'])
        for x in e.get('local_names') or []:
            if isinstance(x, dict) and x.get('source'): u.add(x['source'])
        c = e.get('coordinates') or {}
        if isinstance(c, dict) and c.get('source'): u.add(c['source'])
    return sorted(x for x in u if isinstance(x, str) and x.startswith('http'))
with open(PACK + 'references/sources.md', 'w', encoding='utf-8') as f:
    f.write('# Sources\n\nEvery URL cited in the research files, by topic. Photo sources are in `manifest.json` and `CREDITS.md`.\n\n')
    allu = set()
    for key, title in SEC + [('place', 'The place and its features')]:
        u = urls_of(res.get(key, [])); allu |= set(u)
        f.write(f'## {title} ({len(u)})\n\n' + ''.join(f'- {x}\n' for x in u) + '\n')
    u = sorted({q['source'] for x in at.values() if isinstance(x, dict) for q in x.get('facts', []) if q.get('source')} | {x['monthly_table']['source'] for x in at.values() if isinstance(x, dict) and x.get('monthly_table') and x['monthly_table'].get('source')}); allu |= set(u)
    f.write(f'## Tides, light, weather and sound ({len(u)})\n\n' + ''.join(f'- {x}\n' for x in u) + '\n')
nf = {k: sum(len(e.get('facts') or []) for e in res.get(k, [])) for k, _ in SEC + [('place', '')]}
nf['atmosphere'] = sum(len(x.get('facts', [])) for x in at.values() if isinstance(x, dict))
stats = {'image_files': len(assets), 'by_cat': dict(by_cat), 'by_kind': dict(by_kind), 'by_lic': dict(by_lic), 'facts': nf, 'facts_total': sum(nf.values()), 'entries': {k: len(res.get(k, [])) for k in RF if k != 'atmosphere'}, 'distinct_sources': len(allu)}
json.dump(stats, open(W + 'data/doc_stats.json', 'w'), indent=1); print(json.dumps(stats))
