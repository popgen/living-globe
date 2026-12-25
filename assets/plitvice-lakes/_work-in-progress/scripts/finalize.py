"""Assemble the pack: per-species info.json, manifest.json/csv, CREDITS.md, references/, README.md.
Inputs: work/data/species_assets.json (build_species.py), work/data/site_assets.json (build_site.py), research/*.json, work/research-notes.md (hand-written)."""
import json, os, csv, shutil, re, collections, datetime
SITE = '/home/claude/packs/plitvice-lakes/'; W = SITE + 'work/'; PACK = SITE + 'pack/'; R = SITE + 'research/'
cfg = json.load(open(SITE + 'config.json'))
A = json.load(open(W + 'data/species_assets.json'))
site_assets = json.load(open(W + 'data/site_assets.json')) if os.path.exists(W + 'data/site_assets.json') else {'assets': [], 'skipped': []}
assets = A['assets'] + site_assets['assets']
TODAY = '2026-12-24'
NEAR = cfg['near_km']; REG = cfg['region_km']
def md(s): return (str(s) if s is not None else '').replace('|', '/').replace('\n', ' ').strip()

# ---------- research
RFILES = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants', 'place', 'atmosphere']
res = {}; missing = []
for f in RFILES:
    p = R + f + '.json'
    if os.path.exists(p):
        try: res[f] = json.load(open(p))
        except Exception as e: missing.append(f + '.json (unreadable: ' + repr(e)[:60] + ')')
    else: missing.append(f + '.json')
os.makedirs(PACK + 'references/research', exist_ok=True)
for f in res: shutil.copy(R + f + '.json', PACK + 'references/research/' + f + '.json')
for b in ['RESEARCH-BRIEF.md', 'PLACE-BRIEF.md']: shutil.copy('/home/claude/packkit/' + b, PACK + 'references/research/' + b)
SPF = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']
by_id = {}; by_slug = {}; by_sci = {}; overviews = []; pending = []
for f in SPF:
    for e in res.get(f, []):
        e['_file'] = f + '.json'
        if 'PENDING' in (e.get('confidence_notes') or '') and not e.get('facts'): pending.append(e['slug']); continue      # placeholder never filled in
        if not e.get('scientific_name') or 'overview' in (e.get('slug') or ''): overviews.append(e); continue
        if e.get('inat_taxon_id'): by_id[e['inat_taxon_id']] = e
        by_slug[e['slug']] = e; by_sci[e['scientific_name'].split(' (')[0].strip().lower()] = e
def find_research(tid, slug, sci): return by_id.get(tid) or by_slug.get(slug) or by_sci.get(sci.lower())

# ---------- per-species info.json
rows = []
for s in A['species']:
    e = find_research(s['taxon_id'], s['slug'], s['sci'])
    ph = [a for a in assets if a['file'] in s['photos']]; cu = [a for a in assets if a['file'] in s['cutouts']]
    info = {'slug': s['slug'], 'common_name': s['common'], 'scientific_name': s['sci'], 'inat_taxon_id': s['taxon_id'], 'inat_url': f"https://www.inaturalist.org/taxa/{s['taxon_id']}",
            'group': s['group'], 'folder': f"{s['folder']}/{s['slug']}",
            'research_grade_records_near_site': s.get('local_records'),
            'openly_licensed_observations': s.get('open_licence_obs'),
            'photos': [{'file': a['file'].split('/')[-1], 'taken_near_site': a['taken_near_site'], 'taken_at': a['taken_at'], 'source_url': a['source_url'], 'original_url': a['original_url'],
                        'license': a['license'], 'license_url': a['license_url'], 'attribution': a['attribution'], 'width': a['width'], 'height': a['height'], **({'note': a['note']} if a.get('note') else {})} for a in ph],
            'cutouts': [{'file': a['file'].split('/')[-1], 'pose': a['pose'], 'faces': a['faces'], 'derived_from': a['derived_from'].split('/')[-1], 'source_url': a['source_url'], 'original_url': a['original_url'],
                         'license': a['license'], 'license_url': a['license_url'], 'attribution': a['attribution'], 'width': a['width'], 'height': a['height'], **({'note': a['note']} if a.get('note') else {})} for a in cu],
            'selection_notes': s.get('pick_notes'),
            'more_openly_licensed_photos': s['more'],
            'research': {k: v for k, v in e.items() if not k.startswith('_')} if e else None,
            'research_file': ('references/research/' + e['_file']) if e else None}
    json.dump(info, open(PACK + f"{s['folder']}/{s['slug']}/info.json", 'w'), indent=1, ensure_ascii=False)
    rows.append((s, e, ph, cu))

# ---------- manifest
by_cat = collections.Counter(a['category'] for a in assets); by_kind = collections.Counter(a['kind'] for a in assets); by_lic = collections.Counter(a['license'] for a in assets)
n_sp_photos = sum(1 for s, e, ph, cu in rows if ph)
manifest = {'pack': cfg['slug'], 'title': 'Plitvice Lakes National Park research and asset pack for Living globe', 'generated': TODAY, 'root': 'assets/' + cfg['slug'],
            'site': {'name': cfg['name'], 'region': cfg['region'], 'lat': cfg['lat'], 'lng': cfg['lng'], 'near_km': NEAR, 'region_km': REG},
            'licence_policy': 'Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial (NC) and no-derivatives (ND) licences were excluded. Every asset keeps its own licence and attribution below; CC BY-SA assets and anything derived from them must stay under CC BY-SA.',
            'counts': {'assets': len(assets), 'by_category': dict(by_cat), 'by_kind': dict(by_kind), 'by_license': dict(by_lic), 'species': len(rows), 'species_with_photos': n_sp_photos,
                       'species_with_cutouts': sum(1 for s, e, ph, cu in rows if cu)},
            'fields': {'file': 'path relative to assets/' + cfg['slug'], 'category': 'wildlife | vegetation | environment | features', 'group': 'second-level folder', 'kind': 'photo | cutout (background removed)',
                       'pose': 'cutouts only: what the animal is doing', 'faces': 'cutouts only: left | right | front (as seen in the image)',
                       'subject': 'what the image shows', 'species': 'common name, scientific name and iNaturalist taxon id, or null',
                       'location': 'site photos only: location slug from references/research/place.json, or null',
                       'taken_near_site': f'species photos only: true if photographed within {NEAR} km of the site centre', 'taken_at': 'species photos: place, coordinates, distance from the site centre, date',
                       'source_url': 'page of the original (iNaturalist observation or Wikimedia Commons file page)', 'original_url': 'full-resolution original', 'attribution': 'credit line to show wherever the asset is used',
                       'modifications': 'what was changed', 'derived_from': 'cutouts only: the pack photo the cutout was made from'},
            'assets': assets}
json.dump(manifest, open(PACK + 'manifest.json', 'w'), indent=1, ensure_ascii=False)
COLS = ['file', 'category', 'group', 'kind', 'pose', 'faces', 'subject', 'scientific_name', 'inat_taxon_id', 'location', 'taken_near_site', 'taken_place', 'taken_lat', 'taken_lng', 'taken_km_from_site', 'taken_date',
        'description', 'source', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'author', 'width', 'height', 'modifications', 'derived_from', 'note']
with open(PACK + 'manifest.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(COLS)
    for a in assets:
        t = a.get('taken_at') or {}; sp = a.get('species') or {}
        w.writerow([a['file'], a['category'], a['group'], a['kind'], a.get('pose') or '', a.get('faces') or '', a['subject'], sp.get('scientific_name', ''), sp.get('inat_taxon_id', ''), a.get('location') or '',
                    '' if a.get('taken_near_site') is None else a['taken_near_site'], t.get('place') or '', t.get('lat') if t.get('lat') is not None else '', t.get('lng') if t.get('lng') is not None else '',
                    t.get('km_from_site') if t.get('km_from_site') is not None else '', t.get('date') or '', a['description'], a['source'], a['source_url'], a['original_url'], a['license'], a.get('license_url') or '',
                    a['attribution'], a.get('author') or '', a['width'], a['height'], a.get('modifications') or '', a.get('derived_from') or '', a.get('note') or ''])

# ---------- credits
with open(PACK + 'CREDITS.md', 'w', encoding='utf-8') as f:
    f.write('# Credits\n\nEvery image in this pack, with its licence and credit line. Show the credit line wherever an image, or anything made from it, is used. Cutouts are derived works and carry the licence and credit of the photo they were cut from.\n\n')
    for cat in ['wildlife', 'vegetation', 'features', 'environment']:
        f.write(f'## {cat.capitalize()}\n\n| File | Subject | Licence | Credit | Source |\n|---|---|---|---|---|\n')
        for a in assets:
            if a['category'] == cat: f.write(f"| `{a['file']}` | {md(a['subject'])} | {md(a['license'])} | {md(a['attribution'])} | [source]({a['source_url']}) |\n")
        f.write('\n')

# ---------- species index
def size_line(sz):
    if not sz: return ''
    parts = []
    for k, l in [('length_cm', 'length'), ('height_cm', 'height'), ('wingspan_cm', 'wingspan'), ('weight', 'weight')]:
        v = sz.get(k)
        if v: parts.append(f"{l} {v}" + (' cm' if k.endswith('_cm') and not re.search('[a-z]', str(v)) else ''))
    return '; '.join(parts)
TITLES = [('wildlife/birds', 'Birds'), ('wildlife/mammals', 'Mammals'), ('wildlife/reptiles-amphibians', 'Reptiles and amphibians'), ('wildlife/fish', 'Fish'), ('wildlife/invertebrates', 'Insects'),
          ('wildlife/marine-and-other', 'Snails, slugs, crayfish, millipedes and other invertebrates'), ('vegetation/plants', 'Plants'), ('vegetation/fungi-and-lichens', 'Fungi and lichens')]
with open(PACK + 'references/species-index.md', 'w', encoding='utf-8') as f:
    f.write(f'# Species index\n\nOne row per species folder. "Photos (local)" counts the reference photos in the folder and how many of them were taken within {NEAR} km of the site centre. "Records" is the number of research-grade iNaturalist observations within {NEAR} km. Full facts are in each folder\'s `info.json` and in `references/research/`.\n\n')
    for folder, title in TITLES:
        f.write(f'## {title}\n\n| Species | Scientific name | Folder | Records | Photos (local) | Cutouts (pose, facing) | Size | Habitat zones |\n|---|---|---|---|---|---|---|---|\n')
        for s, e, ph, cu in rows:
            if s['folder'] != folder: continue
            r = e or {}
            f.write(f"| {md(s['common'])} | *{md(s['sci'])}* | `{s['folder']}/{s['slug']}` | {s.get('local_records')} | {len(ph)} ({sum(1 for a in ph if a['taken_near_site'])}) | "
                    f"{'; '.join(a['pose'] + ' / ' + a['faces'] for a in cu) or 'none'} | {md(size_line(r.get('size')))[:110]} | {md(', '.join(r.get('habitat_zones') or []))} |\n")
        f.write('\n')

# ---------- behaviour and scale
GROUPS = [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles, amphibians and fish'), ('animals_invertebrates', 'Insects and other invertebrates'), ('plants', 'Plants, fungi and lichens')]
with open(PACK + 'references/behaviour-and-scale.md', 'w', encoding='utf-8') as f:
    f.write('# Natural behaviour, scale and sourced facts\n\nGenerated from `references/research/*.json`. Every fact there carries the URL it came from; this file is the readable summary. "Animation notes" are the researcher\'s interpretation, not sourced fact. Read `research-notes.md` for doubts and gaps before relying on any single number.\n\n')
    for key, title in GROUPS:
        if key not in res: continue
        f.write(f'# {title}\n\n')
        for e in res[key]:
            f.write(f"## {md(e.get('common_name') or e.get('name') or e['slug'])}" + (f" (*{md(e['scientific_name'])}*)" if e.get('scientific_name') else '') + '\n\n')
            if e.get('slug') in pending: f.write('Research entry not written: the researcher did not reach this species. Photos and cutouts are in the species folder.\n\n'); continue
            if e.get('status_at_site'): f.write(f"**At Plitvice:** {md(e['status_at_site'])}\n\n")
            if e.get('where_seen'): f.write(f"**Where seen:** {md('; '.join(e['where_seen']))}\n\n")
            if e.get('habitat_zones'): f.write(f"**Place it in:** {', '.join('`' + z + '`' for z in e['habitat_zones'])}\n\n")
            sl = size_line(e.get('size'))
            if sl or (e.get('size') or {}).get('notes'): f.write(f"**Size:** {md(sl)}" + (f". {md(e['size'].get('notes'))}" if e['size'].get('notes') else '') + '\n\n')
            for k, l in [('elevation_or_depth_range', 'Elevation or depth'), ('habitat', 'Habitat'), ('appearance', 'Appearance'), ('seasonality', 'Season'), ('conservation_status', 'Conservation')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            if e.get('local_names'): f.write('**Local names:** ' + '; '.join(f"{md(n.get('name'))} ({md(n.get('language'))})" for n in e['local_names']) + '\n\n')
            if e.get('behaviour'):
                f.write('**Behaviour:**\n\n'); [f.write(f"- {md(b)}\n") for b in (e['behaviour'] if isinstance(e['behaviour'], list) else [e['behaviour']])]; f.write('\n')
            if e.get('animation_notes'): f.write(f"**Animation notes (interpretation):** {md(e['animation_notes'])}\n\n")
            if e.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n") for x in e['facts']]; f.write('\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")

# ---------- place and features
place = res.get('place') or []
with open(PACK + 'references/place-and-features.md', 'w', encoding='utf-8') as f:
    f.write('# The place and its features\n\nReadable version of `references/research/place.json`: the site overview, each place a visitor can stand or walk, and notable built and natural features. Location slugs are the ones used in `manifest.json` (`location`) and in the `features/` folder names where a folder matches a place.\n\n')
    if not place: f.write('The place research file was not available when this pack was assembled.\n')
    for typ, title in [('overview', 'Overview'), ('location', 'Places'), ('feature', 'Features')]:
        ents = [e for e in place if e.get('type') == typ]
        if not ents: continue
        f.write(f'# {title}\n\n')
        for e in ents:
            s = e['slug']; f.write(f"## {md(e.get('name') or s)} (`{s}`)\n\n")
            if e.get('other_names'): f.write(f"**Also called:** {md(', '.join(e['other_names']))}\n\n")
            if e.get('parent_location'): f.write(f"**Part of:** `{e['parent_location']}`\n\n")
            c = e.get('coordinates') or {}
            if c.get('lat') is not None: f.write(f"**Coordinates:** {c['lat']}, {c['lng']} ([source]({c.get('source')}))\n\n")
            if e.get('elevation_m') is not None: f.write(f"**Elevation:** {md(e['elevation_m'])} m\n\n")
            for k, l in [('description', 'What it is'), ('dimensions', 'Dimensions'), ('what_you_see_from_here', 'What you see'), ('light_and_season', 'Light and season'), ('wildlife_and_plants_here', 'Wildlife and plants noted here'), ('access', 'Access')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            ph = [a for a in assets if a.get('location') == s]
            if ph:
                folders = sorted({os.path.dirname(a['file']) for a in ph}); f.write(f"**Photos in this pack:** {len(ph)} in " + ', '.join(f'`{x}/`' for x in folders) + '\n\n')
            if e.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n") for x in e['facts']]; f.write('\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")

# ---------- atmosphere
at = res.get('atmosphere') or {}
with open(PACK + 'references/atmosphere.md', 'w', encoding='utf-8') as f:
    f.write('# Climate, water, light, seasons and sound\n\nReadable version of `references/research/atmosphere.json`. "Scene notes" are interpretation. Photos are in `environment/`.\n\n')
    if not at: f.write('The atmosphere research file was not available when this pack was assembled.\n')
    known = [('climate', 'Climate'), ('water', 'Water'), ('sky_and_weather', 'Sky and weather'), ('sun_and_light', 'Sun and light'), ('seasonal_calendar', 'Seasonal calendar'), ('sound', 'Sound'), ('visitor_conditions', 'Visitor conditions')]
    for k, title in known + [(k, k.replace('_', ' ').capitalize()) for k in at if k not in dict(known)]:
        x = at.get(k)
        if not isinstance(x, dict): continue
        f.write(f"## {title}\n\n{md(x.get('summary'))}\n\n")
        t = x.get('monthly_table')
        if isinstance(t, dict) and t.get('months'):
            keys = [kk for kk in t['months'][0] if kk != 'month']
            f.write(f"{md(t.get('station'))} ([source]({t.get('source')}))\n\n| Month | " + ' | '.join(keys) + ' |\n|---|' + '---|' * len(keys) + '\n')
            for m in t['months']: f.write(f"| {m.get('month')} | " + ' | '.join(md(m.get(kk)) for kk in keys) + ' |\n')
            f.write('\n')
        if x.get('facts'):
            f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(q.get('text'))} ([source]({q.get('source')}))\n") for q in x['facts']]; f.write('\n')
        if x.get('computed_not_sourced'): f.write('**Calculated, not sourced:** ' + md(json.dumps(x['computed_not_sourced'], ensure_ascii=False))[:3000] + '\n\n')
        if x.get('scene_notes'): f.write(f"**Scene notes (interpretation):** {md(x['scene_notes'])}\n\n")

# ---------- sources
def urls_of(ents):
    u = set()
    for e in ents:
        for s in e.get('sources') or []:
            if isinstance(s, str): u.add(s)
        for x in e.get('facts') or []:
            if x.get('source'): u.add(x['source'])
    return sorted(u)
with open(PACK + 'references/sources.md', 'w', encoding='utf-8') as f:
    f.write('# Sources\n\nEvery URL cited in the research files, by topic. Photo sources are in `manifest.json` and `CREDITS.md`.\n\n')
    for key, title in GROUPS + [('place', 'The place and its features')]:
        if key not in res: continue
        u = urls_of(res[key]); f.write(f'## {title} ({len(u)})\n\n' + ''.join(f'- {x}\n' for x in u) + '\n')
    if at:
        u = sorted({q['source'] for x in at.values() if isinstance(x, dict) for q in x.get('facts', []) if q.get('source')})
        f.write(f'## Climate, water, light and sound ({len(u)})\n\n' + ''.join(f'- {x}\n' for x in u) + '\n')

# ---------- research notes (hand-written)
if os.path.exists(W + 'research-notes.md'): shutil.copy(W + 'research-notes.md', PACK + 'references/research-notes.md')

nfacts = sum(len(e.get('facts') or []) for k in SPF + ['place'] for e in res.get(k, [])) + sum(len(x.get('facts', [])) for x in at.values() if isinstance(x, dict))
stats = {'assets': len(assets), 'by_cat': dict(by_cat), 'by_kind': dict(by_kind), 'by_lic': dict(by_lic), 'facts': nfacts, 'missing_research': missing,
         'species': len(rows), 'species_with_photos': n_sp_photos, 'animals': sum(1 for s, e, ph, cu in rows if s['folder'].startswith('wildlife')),
         'animals_with_cutouts': sum(1 for s, e, ph, cu in rows if cu), 'no_cutout': [s['slug'] for s, e, ph, cu in rows if s['folder'].startswith('wildlife') and not cu],
         'species_photos': sum(len(ph) for s, e, ph, cu in rows), 'species_photos_local': sum(1 for s, e, ph, cu in rows for a in ph if a['taken_near_site']),
         'species_photos_region': sum(1 for s, e, ph, cu in rows for a in ph if not a['taken_near_site'] and 'wider region' in a['description']),
         'cutouts': sum(len(cu) for s, e, ph, cu in rows), 'site_photos': len(site_assets['assets']), 'more_links': sum(len(s['more']) for s, e, ph, cu in rows),
         'no_research': [s['slug'] for s, e, ph, cu in rows if not e], 'pending_research': pending, 'groups': dict(collections.Counter(s['folder'] for s, e, ph, cu in rows)),
         'place_entries': len(place), 'commons_skipped': len(site_assets.get('skipped', [])), 'sa': sum(1 for a in assets if 'SA' in a['license'])}
json.dump(stats, open(W + 'data/stats.json', 'w'), indent=1)
print(json.dumps(stats, indent=1))
