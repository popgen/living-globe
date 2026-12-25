#!/usr/bin/env python3
"""Write manifest.json, manifest.csv, CREDITS.md, references/ and README.md for the Boulders Beach pack (run after build.py)."""
import json, os, csv, shutil, re, collections
SITE = '/home/claude/packs/boulders-beach'; W = SITE + '/work'; PACK = SITE + '/pack/'; R = SITE + '/research/'
TODAY = '2026-12-24'
cfg = json.load(open(SITE + '/config.json'))
A = json.load(open(W + '/state/assembled.json', encoding='utf-8')); assets = A['assets']; rows = A['species_rows']
os.makedirs(PACK + 'references/research', exist_ok=True)
RFILES = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']; res = {}
for f in RFILES + ['place', 'atmosphere']:
    if os.path.exists(R + f + '.json'):
        try: res[f] = json.load(open(R + f + '.json', encoding='utf-8')); shutil.copy(R + f + '.json', PACK + 'references/research/' + f + '.json')
        except Exception: pass
shutil.copy('/home/claude/packkit/RESEARCH-BRIEF.md', PACK + 'references/research/RESEARCH-BRIEF.md'); shutil.copy('/home/claude/packkit/PLACE-BRIEF.md', PACK + 'references/research/PLACE-BRIEF.md')
def md(s): return (str(s) if s is not None else '').replace('|', '/').replace('\n', ' ').strip()
def link(u): return f'[source]({u})' if u else ''
GROUPS = [('wildlife/birds', 'Birds'), ('wildlife/mammals', 'Mammals'), ('wildlife/reptiles-amphibians', 'Reptiles'), ('wildlife/fish', 'Fish'),
          ('wildlife/invertebrates', 'Insects, spiders and scorpions'), ('wildlife/marine-and-other', 'Marine invertebrates'),
          ('vegetation/plants', 'Plants and green seaweeds'), ('vegetation/fungi-and-lichens', 'Kelps, brown seaweeds and a rust fungus')]
info = {r['slug']: json.load(open(PACK + f"{r['folder']}/{r['slug']}/info.json", encoding='utf-8')) for r in rows}

# ---------------------------------------------------------------- manifest
by_cat = collections.Counter(a['category'] for a in assets); by_kind = collections.Counter(a['kind'] for a in assets); by_lic = collections.Counter(a['license'] for a in assets)
sp_photos = [a for a in assets if a['category'] in ('wildlife', 'vegetation') and a['kind'] == 'photo']; cuts = [a for a in assets if a['kind'] == 'cutout']; site = [a for a in assets if a['category'] in ('features', 'environment')]
manifest = {'pack': 'boulders-beach', 'title': 'Boulders Beach African penguin colony: research and asset pack for Living globe', 'generated': TODAY, 'root': 'assets/boulders-beach',
            'site': {'name': cfg['name'], 'region': cfg['region'], 'lat': cfg['lat'], 'lng': cfg['lng'], 'near_km': cfg['near_km'], 'region_km': cfg['region_km']},
            'licence_policy': 'Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial (NC) and no-derivatives (ND) licences were excluded. Every asset keeps its own licence and attribution below; CC BY-SA assets and anything derived from them (including cutouts) must stay under CC BY-SA.',
            'counts': {'assets': len(assets), 'by_category': dict(by_cat), 'by_kind': dict(by_kind), 'by_license': dict(by_lic), 'species_folders': len(rows), 'species_with_photos': sum(1 for r in rows if r['photos']),
                       'species_with_cutouts': sum(1 for r in rows if r['cuts']), 'species_photos': len(sp_photos), 'cutouts': len(cuts), 'site_photos': len(site)},
            'fields': {'file': 'path relative to assets/boulders-beach', 'category': 'wildlife | vegetation | environment | features', 'group': 'species group folder, or the topic folder for site photos',
                       'kind': 'photo | cutout (background removed, transparent WebP)', 'pose': 'cutouts only: the pose shown, also in the file name', 'faces': 'cutouts only: left | right | front | back | top (seen from above)',
                       'species': 'common name, scientific name and iNaturalist taxon id, or null', 'location': 'location slug from references/research/place.json, or null',
                       'taken_near_site': 'species photos and cutouts: true if photographed within %d km of the site centre, false if not, null if iNaturalist hides the exact coordinates' % cfg['near_km'],
                       'taken_at': 'place name, coordinates, distance from the site centre in km, date', 'source_url': 'page of the original (iNaturalist observation or Wikimedia Commons file page)',
                       'original_url': 'full-resolution original', 'attribution': 'credit line to show wherever the asset is used', 'derived_from': 'cutouts: the pack photo it was cut from, or the original photo URL when that photo is not among the reference photos'},
            'assets': assets}
json.dump(manifest, open(PACK + 'manifest.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
with open(PACK + 'manifest.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['file', 'category', 'group', 'kind', 'pose', 'faces', 'subject', 'scientific_name', 'inat_taxon_id', 'location', 'taken_near_site', 'taken_place', 'taken_lat', 'taken_lng', 'km_from_site', 'taken_date', 'description', 'source', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'author', 'width', 'height', 'modifications', 'derived_from', 'note'])
    for a in assets:
        t = a.get('taken_at') or {}; sp = a.get('species') or {}
        w.writerow([a['file'], a['category'], a['group'], a['kind'], a.get('pose', ''), a.get('faces', ''), a['subject'], sp.get('scientific_name', ''), sp.get('inat_taxon_id', ''), a.get('location') or '',
                    '' if a.get('taken_near_site') is None else a['taken_near_site'], t.get('place') or '', t.get('lat') if t.get('lat') is not None else '', t.get('lng') if t.get('lng') is not None else '',
                    t.get('km_from_site') if t.get('km_from_site') is not None else '', t.get('date') or '', a['description'], a['source'], a['source_url'], a['original_url'], a['license'], a.get('license_url') or '',
                    a['attribution'], a.get('author') or '', a['width'], a['height'], a.get('modifications') or '', a.get('derived_from') or '', a.get('note', '')])

# ---------------------------------------------------------------- credits
with open(PACK + 'CREDITS.md', 'w', encoding='utf-8') as f:
    f.write('# Credits\n\nEvery image in this pack, with its licence and credit line. Show the credit line wherever an image, or anything made from it, is used. Cutouts are derived works: they carry the licence and credit of the photo they were cut from, and a cutout made from a CC BY-SA photo is itself CC BY-SA.\n\n')
    for cat in ['wildlife', 'vegetation', 'features', 'environment']:
        f.write(f'## {cat.capitalize()}\n\n| File | Subject | Licence | Credit | Source |\n|---|---|---|---|---|\n')
        for a in assets:
            if a['category'] == cat: f.write(f"| `{a['file']}` | {md(a['subject'])}{' (cutout: ' + a['pose'] + ')' if a['kind'] == 'cutout' else ''} | {md(a['license'])} | {md(a['attribution'])} | [source]({a['source_url']}) |\n")
        f.write('\n')

# ---------------------------------------------------------------- species index
def size_line(sz):
    if not sz: return ''
    parts = []
    for k, l in [('length_cm', 'length'), ('height_cm', 'height'), ('wingspan_cm', 'wingspan'), ('weight', 'weight')]:
        v = sz.get(k)
        if v not in (None, '', []): parts.append(f"{l} {v}" + (' cm' if k.endswith('_cm') and not re.search('[a-z]', str(v)) else ''))
    return '; '.join(parts)
amap = {a['file']: a for a in assets}
with open(PACK + 'references/species-index.md', 'w', encoding='utf-8') as f:
    f.write(f"# Species index\n\nOne row per species folder. \"Records\" is the number of research-grade iNaturalist observations within {cfg['near_km']} km of the site centre when the species list was drawn up. \"Photos (near)\" counts reference photos in the folder and, in brackets, how many were taken within {cfg['near_km']} km. Full facts are in each folder's `info.json` and in `references/research/`.\n\n")
    for folder, title in GROUPS:
        f.write(f'## {title}\n\n| Species | Scientific name | Folder | Records | Photos (near) | Cutouts: pose (faces) | Size | Habitat zones |\n|---|---|---|---|---|---|---|---|\n')
        for r in rows:
            if r['folder'] != folder: continue
            e = info[r['slug']].get('research') or {}
            near = sum(1 for p in r['photos'] if amap[p].get('taken_near_site'))
            cl = ', '.join(f"{amap[c]['pose']} ({amap[c]['faces']})" for c in r['cuts']) or ('none' if folder.startswith('wildlife') else 'n/a')
            f.write(f"| {md(r['common'])} | *{md(r['sci'])}* | `{folder}/{r['slug']}` | {r['records']} | {len(r['photos'])} ({near}) | {cl} | {md(size_line(e.get('size')))[:110]} | {md(', '.join(e.get('habitat_zones') or []))} |\n")
        f.write('\n')

# ---------------------------------------------------------------- behaviour and scale
with open(PACK + 'references/behaviour-and-scale.md', 'w', encoding='utf-8') as f:
    f.write('# Natural behaviour, scale and sourced facts\n\nGenerated from `references/research/*.json`. Every fact there carries the URL it came from; this file is the readable summary. "Animation notes" are the researcher\'s interpretation, not sourced fact. Read `research-notes.md` for doubts and gaps before relying on any single number.\n\n')
    for folder, title in GROUPS:
        f.write(f'# {title}\n\n')
        for r in rows:
            if r['folder'] != folder: continue
            e = info[r['slug']].get('research')
            f.write(f"## {md(r['common'])} (*{md(r['sci'])}*)\n\n")
            if not e: f.write('No research entry was delivered for this species. Photos and links only.\n\n'); continue
            if e.get('local_names'): f.write('**Local names:** ' + '; '.join(f"{md(n.get('name'))} ({md(n.get('language'))})" for n in e['local_names'] if isinstance(n, dict) and n.get('name')) + '\n\n')
            if e.get('status_at_site'): f.write(f"**At Boulders:** {md(e['status_at_site'])}\n\n")
            if e.get('where_seen'): f.write(f"**Where seen:** {md('; '.join(e['where_seen']) if isinstance(e['where_seen'], list) else e['where_seen'])}\n\n")
            if e.get('habitat_zones'): f.write(f"**Habitat zones (for placement):** {', '.join('`' + z + '`' for z in e['habitat_zones'])}\n\n")
            sz = e.get('size') if isinstance(e.get('size'), dict) else {}
            sl = size_line(sz)
            if sl or sz.get('notes'): f.write(f"**Size:** {md(sl) or 'no sourced figure'}" + (f". {md(sz.get('notes'))}" if sz.get('notes') else '') + '\n\n')
            for k, l in [('elevation_or_depth_range', 'Elevation or depth'), ('habitat', 'Habitat'), ('appearance', 'Appearance'), ('seasonality', 'Season'), ('conservation_status', 'Conservation')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            if e.get('behaviour'):
                f.write('**Behaviour:**\n\n'); [f.write(f"- {md(b)}\n") for b in (e['behaviour'] if isinstance(e['behaviour'], list) else [e['behaviour']])]; f.write('\n')
            if e.get('animation_notes'): f.write(f"**Animation notes (interpretation):** {md(e['animation_notes'])}\n\n")
            if e.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x.get('text'))} ({link(x.get('source'))})\n") for x in e['facts'] if isinstance(x, dict)]; f.write('\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")

# ---------------------------------------------------------------- place and features
place = res.get('place') or []
with open(PACK + 'references/place-and-features.md', 'w', encoding='utf-8') as f:
    f.write('# The place: locations and features\n\nReadable version of `references/research/place.json`. The slugs are the location names used in `manifest.json` (`location`) and, where photos exist, the folder names under `features/`. Species placement within the site is approximate (see `research-notes.md`).\n\n')
    if not place: f.write('The place research file was not delivered.\n')
    for e in place:
        s = e.get('slug'); f.write(f"## {md(e.get('name'))} (`{s}`)\n\n*{md(e.get('type'))}*" + (f", part of `{e['parent_location']}`" if e.get('parent_location') else '') + (('. Also called: ' + ', '.join(e['other_names'])) if e.get('other_names') else '') + '\n\n')
        c = e.get('coordinates') or {}
        f.write((f"**Coordinates:** {c['lat']}, {c['lng']} ({link(c.get('source'))})\n\n") if c.get('lat') is not None else '**Coordinates:** none sourced\n\n')
        if e.get('elevation_m') is not None: f.write(f"**Elevation:** {md(e['elevation_m'])} m\n\n")
        for k, l in [('description', 'What it is'), ('dimensions', 'Measurements'), ('what_you_see_from_here', 'What you see from here'), ('access', 'Access'), ('light_and_season', 'Light, season and tide'), ('wildlife_and_plants_here', 'Wildlife and plants here')]:
            if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
        ph = [a for a in site if a.get('location') == s]
        if ph: f.write(f"**Photos in this pack:** {len(ph)} in " + ', '.join(f'`{x}/`' for x in sorted({os.path.dirname(a['file']) for a in ph})) + '\n\n')
        else: f.write('**Photos in this pack:** none filed under this slug\n\n')
        if e.get('facts'):
            f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x.get('text'))} ({link(x.get('source'))})\n") for x in e['facts'] if isinstance(x, dict)]; f.write('\n')
        if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")

# ---------------------------------------------------------------- atmosphere
at = res.get('atmosphere') or {}
def table(lst):
    keys = []
    for x in lst:
        for k in x:
            if k not in keys: keys.append(k)
    out = '| ' + ' | '.join(md(k) for k in keys) + ' |\n|' + '---|' * len(keys) + '\n'
    for x in lst: out += '| ' + ' | '.join(md(x.get(k, '')) for k in keys) + ' |\n'
    return out + '\n'
def generic(v):
    if isinstance(v, list) and v and all(isinstance(x, dict) for x in v): return table(v)
    if isinstance(v, list): return ''.join(f'- {md(x)}\n' for x in v) + '\n'
    if isinstance(v, dict):
        out = ''
        meta = {k: x for k, x in v.items() if not isinstance(x, (list, dict))}
        if meta: out += '; '.join(f"{md(k)}: {md(x) if k != 'source' else link(x)}" for k, x in meta.items()) + '\n\n'
        for k, x in v.items():
            if isinstance(x, (list, dict)): out += f'*{md(k)}*\n\n' + generic(x)
        return out
    return md(v) + '\n\n'
TITLES = {'climate': 'Climate', 'water': 'Sea, tides and water', 'sky_and_weather': 'Sky and weather', 'sun_and_light': 'Sun and light', 'seasonal_calendar': 'Seasonal calendar', 'sound': 'Sound', 'visitor_conditions': 'Visitor conditions'}
with open(PACK + 'references/atmosphere.md', 'w', encoding='utf-8') as f:
    f.write('# Atmosphere: climate, sea, weather, light, seasons and sound\n\nReadable version of `references/research/atmosphere.json`. "Scene notes" are the researcher\'s interpretation. Photos are in `environment/`.\n\n')
    if not at: f.write('The atmosphere research file was not delivered.\n')
    for k in list(TITLES) + [k for k in at if k not in TITLES]:
        x = at.get(k)
        if not isinstance(x, dict): continue
        f.write(f"## {TITLES.get(k, k)}\n\n{md(x.get('summary'))}\n\n")
        for kk, vv in x.items():
            if kk in ('summary', 'facts', 'scene_notes', 'computed_not_sourced', 'confidence_notes'): continue
            f.write(f"### {kk.replace('_', ' ').capitalize()}\n\n" + generic(vv))
        if x.get('facts'):
            f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(q.get('text'))} ({link(q.get('source'))})\n") for q in x['facts'] if isinstance(q, dict)]; f.write('\n')
        if x.get('computed_not_sourced'): f.write('**Calculated by the researcher, not sourced:**\n\n' + generic(x['computed_not_sourced']))
        if x.get('scene_notes'): f.write(f"**Scene notes (interpretation):** {md(x['scene_notes'])}\n\n")
        if x.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(x['confidence_notes'])}\n\n")

# ---------------------------------------------------------------- sources
def urls_in(o, acc, key=None):
    if isinstance(o, dict):
        for k, v in o.items(): urls_in(v, acc, k)
    elif isinstance(o, list):
        for v in o: urls_in(v, acc, key)
    elif isinstance(o, str) and key in ('source', 'sources') and o.strip().startswith('http'): acc.add(o.strip())
    return acc
nsrc = {}
with open(PACK + 'references/sources.md', 'w', encoding='utf-8') as f:
    f.write('# Sources\n\nEvery URL cited as a source in the research files, by topic. Photo sources are in `manifest.json` and `CREDITS.md`.\n\n')
    for k, title in [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles and fish'), ('animals_invertebrates', 'Insects, spiders and marine invertebrates'), ('plants', 'Plants, seaweeds and fungi'), ('place', 'Place and features'), ('atmosphere', 'Atmosphere')]:
        if k not in res: f.write(f'## {title}\n\nResearch file not delivered.\n\n'); continue
        u = sorted(urls_in(res[k], set())); nsrc[k] = len(u)
        f.write(f'## {title} ({len(u)})\n\n' + ''.join(f'- {x}\n' for x in u) + '\n')

# ---------------------------------------------------------------- research notes
def nfacts(o):
    if isinstance(o, dict): return (len(o['facts']) if isinstance(o.get('facts'), list) else 0) + sum(nfacts(v) for k, v in o.items() if k != 'facts')
    if isinstance(o, list): return sum(nfacts(v) for v in o)
    return 0
facts = {k: nfacts(v) for k, v in res.items()}
hdr = open(W + '/notes_header.md', encoding='utf-8').read() if os.path.exists(W + '/notes_header.md') else '# Research notes: doubts, gaps and conflicts\n\n'
no_res = [r for r in rows if not r['research']]
miss = []
for m_ in A['missing_research']: miss.append(f"- **`{m_}` was not delivered** by the time the pack was assembled.")
if no_res: miss.append(f"- **{len(no_res)} species have no research entry at all** (photos" + (" and cutouts" if any(r['cuts'] for r in no_res) else "") + " only): " + ', '.join(r['common'] for r in no_res) + '.')
if not miss: miss.append('- All six research files were delivered and every species has an entry.')
spot = open(W + '/spotchecks.md', encoding='utf-8').read().strip() if os.path.exists(W + '/spotchecks.md') else '- No facts were re-checked after the research.'
hdr = hdr.replace('@@MISSING@@', '\n'.join(miss)).replace('@@SPOTCHECKS@@', spot)
with open(PACK + 'references/research-notes.md', 'w', encoding='utf-8') as f:
    f.write(hdr.rstrip() + '\n\n## Every confidence note, as written by the researchers\n\n')
    for k, title in [('place', 'Place and features'), ('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles and fish'), ('animals_invertebrates', 'Insects, spiders and marine invertebrates'), ('plants', 'Plants, seaweeds and fungi')]:
        if k not in res: f.write(f'### {title}\n\nResearch file not delivered.\n\n'); continue
        f.write(f'### {title}\n\n')
        for e in res[k]:
            if e.get('confidence_notes'): f.write(f"- **{md(e.get('common_name') or e.get('name') or e.get('slug'))}:** {md(e['confidence_notes'])}\n")
        f.write('\n')
    if isinstance(at, dict):
        notes = [(k, x.get('confidence_notes')) for k, x in at.items() if isinstance(x, dict) and x.get('confidence_notes')] + ([('general', at['confidence_notes'])] if isinstance(at.get('confidence_notes'), str) else [])
        if notes: f.write('### Atmosphere\n\n' + ''.join(f'- **{md(k)}:** {md(v)}\n' for k, v in notes) + '\n')

tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
stats = {'assets': len(assets), 'species_photos': len(sp_photos), 'species_photos_near': sum(1 for a in sp_photos if a.get('taken_near_site')), 'species_photos_region': sum(1 for a in sp_photos if a.get('taken_near_site') is False),
         'species_photos_unknown': sum(1 for a in sp_photos if a.get('taken_near_site') is None), 'cutouts': len(cuts), 'cutouts_near': sum(1 for a in cuts if a.get('taken_near_site')), 'site_photos': len(site), 'by_cat': dict(by_cat), 'by_lic': dict(by_lic),
         'species': len(rows), 'species_with_cutouts': sum(1 for r in rows if r['cuts']), 'animals': sum(1 for r in rows if r['folder'].startswith('wildlife')), 'facts': facts, 'facts_total': sum(facts.values()), 'sources': nsrc,
         'more_links': sum(r['more'] for r in rows), 'entries': {k: len(v) for k, v in res.items()}, 'MB_before_readme': round(tot / 1e6, 2),
         'missing_research': A['missing_research'], 'site_skipped': A['site_skipped'], 'no_cut': A['no_cut'], 'no_photo': A['no_photo'],
         'penguin_cutouts': [amap[c]['pose'] + ' (' + amap[c]['faces'] + ')' for r in rows if r['slug'] == 'african-penguin' for c in r['cuts']],
         'by_group': {t: sum(1 for r in rows if r['folder'] == fo) for fo, t in GROUPS}, 'site_by_topic': dict(collections.Counter(a['group'] for a in site)),
         'share_alike': sum(1 for a in assets if 'SA' in a['license']), 'site_from_commons': sum(1 for a in site if a['source'] == 'Wikimedia Commons'), 'site_from_inat': sum(1 for a in site if a['source'] == 'iNaturalist'), 'species_without_research': [r['slug'] for r in rows if not r['research']]}
json.dump(stats, open(W + '/state/stats.json', 'w'), indent=1); print(json.dumps(stats, indent=1))
